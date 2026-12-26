"""python -B -m unittest discover tests   (from the skill folder; needs no GPU, no network)"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from cut_silences import framing, pieces, sentences, to_gap  # noqa: E402
from lib.speakable import num2words, speakable  # noqa: E402


def cut(quiet, a=0, b=9, words=()):
    return [(round(x, 2), round(y, 2)) for x, y in pieces(quiet, a, b, 0.08, 0.12, words)]


def w(*items):
    return [{"text": t, "start": a, "end": b} for t, a, b in items]


class Pauses(unittest.TestCase):
    def test_pause_in_the_middle(self):
        self.assertEqual(cut([(3, 5)]), [(0, 3.12), (4.92, 9)])

    def test_silent_start_and_end_go_whole(self):
        self.assertEqual(cut([(0, 1), (8, None)]), [(0.92, 8.12)])

    def test_quiet_word_is_kept(self):
        self.assertEqual(cut([(3, 6)], words=w(("oi", 4, 4.5))), [(0, 3.12), (4, 4.5), (5.92, 9)])

    def test_word_that_starts_early_in_the_transcript(self):
        self.assertEqual(cut([(3, 5)], words=w(("cedo", 4.2, 5.6))), [(0, 3.12), (4.92, 9)])

    def test_quiet_word_at_the_edge_of_a_pause(self):
        self.assertEqual(cut([(3, 6)], words=w(("fim", 3.05, 3.5))), [(0, 3.5), (5.92, 9)])
        self.assertEqual(cut([(3, 6)], words=w(("fim", 2.8, 3.5))), [(0, 3.5), (5.92, 9)])
        self.assertEqual(cut([(3, 6)], words=w(("e", 5.7, 5.97))), [(0, 3.12), (5.7, 9)])
        self.assertEqual(cut([(3, None)], words=w(("fim", 3.05, 3.5))), [(0, 3.5)])

    def test_stretch(self):
        self.assertEqual(cut([(3, 5)], 6, 8), [(6, 8)])
        self.assertEqual(cut([(3, 7)], 6, 8), [(6.92, 8)])

    def test_all_silent_keeps_the_file(self):
        self.assertEqual(cut([(0, 9)]), [(0, 9)])

    def test_sentences(self):
        words = w(("Oi.", 0, 0.5), ("Tudo", 1, 1.4), ("certo", 1.5, 2), ("depois", 4, 4.5))
        self.assertEqual([len(s) for s in sentences(words)], [1, 2, 1])
        self.assertEqual((to_gap(1.4, words, "start"), to_gap(1.6, words, "end")), (1, 2))

    def test_framing_rejects_nonsense(self):
        for bad in ("3", "x", "stack:1", "stack:0.1,7"):
            self.assertRaises(ValueError, framing, bad)


@unittest.skipIf(num2words is None, "needs num2words: run with the venv python")
class Speech(unittest.TestCase):
    def test_numbers_in_words(self):
        s = speakable("Custa R$ 90 às 17h30.", "pt-BR")
        self.assertFalse(any(c.isdigit() for c in s), s)
        self.assertIn("noventa reais", s)

    def test_not_a_number(self):
        for s in ("Python 3.12.4", "em 26.12.2026", "1,2,3 e já", "3.12.4%", "R$ 1.2.3"):
            for lang in ("pt-BR", "en"):
                speakable(s, lang)
        self.assertEqual(speakable("Python 3.12.4", "pt-BR"), "Python 3.12.4")


if __name__ == "__main__":
    unittest.main()
