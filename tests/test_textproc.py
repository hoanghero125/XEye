import random

import pytest

from textproc import Chunker, normalize_for_tts


def run_chunker(text: str, seed: int = 0) -> list[str]:
    """Feed `text` in random 1-4 character pieces, the way streamed tokens arrive."""
    rng = random.Random(seed)
    chunker, out, i = Chunker(), [], 0
    while i < len(text):
        n = rng.randint(1, 4)
        out += chunker.feed(text[i:i + n])
        i += n
    return out + chunker.flush()


def words(n: int, word: str = "một") -> str:
    return " ".join([word] * n)


@pytest.mark.parametrize("seed", range(5))
def test_first_chunk_cuts_at_sentence_end(seed):
    chunks = run_chunker("Đây là tờ năm mươi nghìn. Nó còn mới.", seed)
    assert chunks[0] == "Đây là tờ năm mươi nghìn."


@pytest.mark.parametrize("seed", range(5))
def test_first_chunk_comma_after_10_syllables(seed):
    chunks = run_chunker(words(11) + ", rồi tiếp tục nói thêm.", seed)
    assert chunks[0] == words(11) + ","


@pytest.mark.parametrize("seed", range(5))
def test_first_chunk_no_comma_cut_before_10_syllables(seed):
    chunks = run_chunker(words(5) + ", rồi tiếp tục nói thêm.", seed)
    assert chunks[0] == words(5) + ", rồi tiếp tục nói thêm."


@pytest.mark.parametrize("seed", range(5))
def test_first_chunk_hard_cut_over_20_syllables(seed):
    chunks = run_chunker(words(25), seed)
    assert len(chunks[0].split()) in (20, 21)
    assert " ".join(chunks).split() == words(25).split()


@pytest.mark.parametrize("seed", range(5))
def test_no_split_inside_numbers(seed):
    chunks = run_chunker("Giá 50.000 đồng, nặng 37,5 kg. Hết.", seed)
    assert not any(c.endswith("50.") or c.endswith("37,") for c in chunks)
    assert " ".join(chunks) == "Giá 50.000 đồng, nặng 37,5 kg. Hết."


@pytest.mark.parametrize("seed", range(5))
def test_later_short_sentence_merged(seed):
    first = "Đây là bàn làm việc."
    rest = "Ngắn. Câu thứ hai dài hơn một chút để vượt bốn mươi ký tự."
    chunks = run_chunker(first + " " + rest, seed)
    assert chunks == [first, rest]


@pytest.mark.parametrize("seed", range(5))
def test_later_long_sentences_split(seed):
    first = "Đây là bàn làm việc."
    s2 = "Trên bàn có một máy tính xách tay màu bạc đang mở."
    s3 = "Bên cạnh là một cốc cà phê và vài tờ giấy ghi chú."
    assert run_chunker(f"{first} {s2} {s3}", seed) == [first, s2, s3]


def test_flush_returns_remainder():
    chunker = Chunker()
    assert chunker.feed("Chưa xong câu") == []
    assert chunker.flush() == ["Chưa xong câu"]


def test_flush_on_empty_returns_empty():
    assert Chunker().flush() == []


def test_punctuation_waits_for_following_whitespace():
    chunker = Chunker()
    assert chunker.feed("Giá 50.") == []          # could still be 50.000
    assert chunker.feed("000 đồng. ") == ["Giá 50.000 đồng."]


# Spec §3 table — sea-g2p 0.11.0 output, verbatim.
@pytest.mark.parametrize("raw, expected", [
    ("Đây là tờ 50.000đ.",
     "đây là tờ năm mươi nghìn đồng."),
    ("Thuốc Paracetamol 500mg, uống 2 viên/ngày sau ăn.",
     "thuốc paracetamol năm trăm mi li gam, uống hai viên trên ngày sau ăn."),
    ("Hạn sử dụng: 12/2027.",
     "hạn sử dụng, tháng mười hai năm hai nghìn không trăm hai mươi bảy."),
    ("Biển báo tốc độ tối đa 60km/h, cách 200m.",
     "biển báo tốc độ tối đa sáu mươi ki lô mét trên giờ, cách hai trăm mét."),
])
def test_normalize_spec_table(raw, expected):
    assert normalize_for_tts(raw).replace("\n", " ") == expected


def test_normalize_strips_en_tags():
    out = normalize_for_tts("Giá 100 USD.")
    assert "<en>" not in out and "</en>" not in out
    assert "một trăm" in out


def test_normalize_keeps_sentence_breaks():
    assert "\n" in normalize_for_tts("Xin chào. Hôm nay đẹp.")


def test_normalize_empty():
    assert normalize_for_tts("   ") == ""
