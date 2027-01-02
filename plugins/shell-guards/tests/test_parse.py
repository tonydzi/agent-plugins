"""Parser tests: the command reader must split where the shell splits and nowhere else.

What these tests guard: quoting (a separator inside quotes is text), subshell
depth, redirections, heredoc bodies and pipeline grouping. Every guard
depends on these; a parser slip shows up as a false alarm or a miss.
"""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))

from shellguards import parse  # noqa: E402


def names(cmd):
    return [s.name for s in parse.parse(cmd)[0]]


class TestSegments(unittest.TestCase):
    def test_splits_on_operators(self):
        self.assertEqual(names("a; b && c || d | e & f\ng"), list("abcdefg"))

    def test_separators_inside_quotes_are_text(self):
        """`;`, `|` and `&&` inside quotes do not start a new command."""
        self.assertEqual(names("echo 'a; rm x' \"b && cd y\" c\\;d"), ["echo"])

    def test_command_substitution_is_opaque(self):
        segs, _ = parse.parse("x=$(cd a && ls | wc -l); echo $x")
        self.assertEqual([s.name for s in segs], ["", "echo"])

    def test_subshell_depth(self):
        segs, _ = parse.parse("(cd a && make); ls")
        self.assertEqual([(s.name, s.depth) for s in segs], [("cd", 1), ("make", 1), ("ls", 0)])

    def test_keywords_assignments_and_wrappers_are_peeled(self):
        segs, _ = parse.parse("if FOO=1 sudo -u sam env BAR=2 /usr/bin/make -j4; then :; fi")
        self.assertEqual(segs[0].name, "make")
        self.assertEqual(segs[0].keywords, ["if"])
        self.assertEqual([t.raw for t in segs[0].args], ["-j4"])

    def test_comment_is_dropped(self):
        self.assertEqual(names("ls # cd /tmp; rm -rf /"), ["ls"])
        self.assertEqual(names("echo a#b"), ["echo"])

    def test_unbalanced_quote_does_not_raise(self):
        self.assertEqual(names("echo 'abc"), ["echo"])
        self.assertEqual(names('echo "abc'), ["echo"])
        self.assertEqual(names("echo $(abc"), ["echo"])


class TestRedirects(unittest.TestCase):
    def test_redirect_targets(self):
        segs, _ = parse.parse("make > out.txt 2>> err.txt < in.txt")
        self.assertEqual([(op, t.val) for op, t in segs[0].redirects],
                         [(">", "out.txt"), ("2>>", "err.txt"), ("<", "in.txt")])
        self.assertEqual([t.raw for t in segs[0].args], [])

    def test_fd_duplication_is_not_a_file(self):
        segs, _ = parse.parse("make 2>&1 | tail")
        self.assertEqual([(op, t.val) for op, t in segs[0].redirects], [("2>&", "1")])
        self.assertEqual([s.name for s in segs], ["make", "tail"])

    def test_ampersand_redirect_is_not_background(self):
        segs, _ = parse.parse("make &> all.log; ls")
        self.assertEqual([s.name for s in segs], ["make", "ls"])
        self.assertEqual(segs[0].redirects[0][0], "&>")

    def test_double_bracket_comparison_is_not_a_redirect(self):
        segs, _ = parse.parse("[[ $a > $b ]] && echo yes")
        self.assertEqual(segs[0].redirects, [])


class TestHeredocs(unittest.TestCase):
    def test_body_is_not_parsed_as_commands(self):
        segs, docs = parse.parse("cat > a.txt <<EOF\nrm -rf /; cd /tmp\nEOF\nls")
        self.assertEqual([s.name for s in segs], ["cat", "ls"])
        self.assertEqual(docs[0]["body"], "rm -rf /; cd /tmp")
        self.assertFalse(docs[0]["quoted"])
        self.assertEqual(docs[0]["seg"], 0)

    def test_quoted_delimiter_forms(self):
        for op in ("<<'EOF'", '<<"EOF"', "<<\\EOF"):
            _, docs = parse.parse("cat %s\nx\nEOF" % op)
            self.assertTrue(docs[0]["quoted"], op)
            self.assertEqual(docs[0]["delim"], "EOF")

    def test_dash_form_strips_tabs_before_delimiter(self):
        segs, docs = parse.parse("cat <<-EOF\n\tline\n\tEOF\nls")
        self.assertEqual(docs[0]["body"], "\tline")
        self.assertEqual([s.name for s in segs], ["cat", "ls"])

    def test_here_string_is_not_a_heredoc(self):
        segs, docs = parse.parse("read -r a b <<< \"$line\"; echo $a")
        self.assertEqual(docs, [])
        self.assertEqual([s.name for s in segs], ["read", "echo"])


class TestPipelines(unittest.TestCase):
    def test_grouping_and_links(self):
        segs, _ = parse.parse("a | b | c && d; e")
        pipes = parse.pipelines(segs)
        self.assertEqual([[s.name for s in p.stages] for p in pipes], [["a", "b", "c"], ["d"], ["e"]])
        self.assertEqual([p.link for p in pipes], ["&&", ";", ""])

    def test_link_after_closing_parenthesis(self):
        segs, _ = parse.parse("(a | b) && c")
        pipes = parse.pipelines(segs)
        self.assertEqual([[s.name for s in p.stages] for p in pipes], [["a", "b"], ["c"]])
        self.assertEqual(pipes[0].link, "&&")

    def test_positionals(self):
        segs, _ = parse.parse("grep -n -e pat -- -x file ''")
        self.assertEqual([t.val for t in parse.positionals(segs[0].args, ("-e",))], ["-x", "file", ""])
        segs, _ = parse.parse("sed -i '' s/a/b/ f.txt")
        self.assertEqual([t.val for t in parse.positionals(segs[0].args)], ["s/a/b/", "f.txt"])


if __name__ == "__main__":
    unittest.main()
