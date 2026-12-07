from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from PIL import Image

EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
POSTER_DIR = Path(__file__).resolve().parent
RENDER_SCRIPT = POSTER_DIR / "render_poster.py"


def generate_with_qrcode(url: str, out_path: Path, size: int = 640) -> bool:
    try:
        import qrcode
    except ImportError:
        return False

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=12,
        border=3,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1c1914", back_color="#f6efe0").convert("RGB")
    img = img.resize((size, size), Image.Resampling.NEAREST)
    img.save(out_path, format="PNG")
    return True


def generate_with_edge(url: str, out_path: Path, size: int = 640) -> None:
    """Offline fallback: uses PyMuPDF/Edge or Pillow? Uses a pure-Python ISO-18004 minimal QR encoder?
    Instead, let's check pure-Python segno / qrcode / playwright."""
    raise RuntimeError("qrcode package not installed")


# Pure-Python minimal QR encoder fallback (Byte mode, ECC-M/H via compact implementation)
# Wait: let's inspect if qrcode or segno is available, otherwise install/use pure-Python QR matrix!
def _pure_python_qr_matrix(data: str) -> list[list[bool]]:
    """Minimal self-contained QR Code (Byte mode, ECC-M, Versions 1..10) — zero external dependencies."""
    raw = data.encode("utf-8")
    # Version capacities in bytes for ECC-M: V1=14, V2=26, V3=42, V4=62, V5=84, V6=106, V7=122, V8=152, V9=180, V10=213
    # Format: (version, total_codewords, ec_per_block, g1_blocks, g1_data, g2_blocks, g2_data)
    SPECS = [
        (1, 26, 10, 1, 16, 0, 0),
        (2, 44, 16, 1, 28, 0, 0),
        (3, 70, 26, 1, 44, 0, 0),
        (4, 100, 18, 2, 32, 0, 0),
        (5, 134, 24, 2, 43, 0, 0),
        (6, 172, 16, 4, 27, 0, 0),
        (7, 196, 18, 4, 31, 0, 0),
        (8, 242, 22, 2, 38, 2, 39),
        (9, 292, 22, 3, 36, 2, 37),
        (10, 346, 26, 4, 43, 1, 44),
    ]
    ALIGN_POS = {
        1: [],
        2: [6, 18],
        3: [6, 22],
        4: [6, 26],
        5: [6, 30],
        6: [6, 34],
        7: [6, 22, 38],
        8: [6, 24, 42],
        9: [6, 26, 46],
        10: [6, 28, 50],
    }

    chosen = None
    for spec in SPECS:
        ver, _, _, b1, d1, b2, d2 = spec
        cap_bits = (b1 * d1 + b2 * d2) * 8
        char_len_bits = 8 if ver <= 9 else 16
        if 4 + char_len_bits + len(raw) * 8 <= cap_bits:
            chosen = spec
            break
    if chosen is None:
        raise ValueError("URL too long (>200 bytes) for built-in fallback QR encoder; please `pip install qrcode`.")

    ver, total_cw, ec_len, b1, d1, b2, d2 = chosen
    data_cw_count = b1 * d1 + b2 * d2

    bits: list[int] = []

    def push_bits(val: int, length: int) -> None:
        for i in range(length - 1, -1, -1):
            bits.append((val >> i) & 1)

    push_bits(0b0100, 4)  # Byte mode
    push_bits(len(raw), 8 if ver <= 9 else 16)
    for byte in raw:
        push_bits(byte, 8)
    term = min(4, data_cw_count * 8 - len(bits))
    push_bits(0, term)
    while len(bits) % 8 != 0:
        bits.append(0)
    pad_bytes = [0xEC, 0x11]
    idx = 0
    while len(bits) < data_cw_count * 8:
        push_bits(pad_bytes[idx % 2], 8)
        idx += 1

    data_bytes = [sum(bits[i + j] << (7 - j) for j in range(8)) for i in range(0, len(bits), 8)]

    # GF(256) with poly 0x11D
    exp = [0] * 512
    log = [0] * 256
    x = 1
    for i in range(255):
        exp[i] = x
        log[x] = i
        x <<= 1
        if x & 0x100:
            x ^= 0x11D
    for i in range(255, 512):
        exp[i] = exp[i - 255]

    def gf_mul(a: int, b: int) -> int:
        return 0 if (a == 0 or b == 0) else exp[log[a] + log[b]]

    def rs_poly(n: int) -> list[int]:
        g = [1]
        for i in range(n):
            nxt = [0] * (len(g) + 1)
            for j, c in enumerate(g):
                nxt[j] ^= c
                nxt[j + 1] ^= gf_mul(c, exp[i])
            g = nxt
        return g

    def rs_rem(msg: list[int], gen: list[int]) -> list[int]:
        res = list(msg) + [0] * (len(gen) - 1)
        for i in range(len(msg)):
            coef = res[i]
            if coef != 0:
                for j in range(1, len(gen)):
                    res[i + j] ^= gf_mul(gen[j], coef)
        return res[len(msg):]

    gen = rs_poly(ec_len)
    blocks_d: list[list[int]] = []
    blocks_e: list[list[int]] = []
    off = 0
    for count, dlen in ((b1, d1), (b2, d2)):
        for _ in range(count):
            blk = data_bytes[off:off + dlen]
            off += dlen
            blocks_d.append(blk)
            blocks_e.append(rs_rem(blk, gen))

    interleaved: list[int] = []
    max_d = max(len(b) for b in blocks_d)
    for i in range(max_d):
        for b in blocks_d:
            if i < len(b):
                interleaved.append(b[i])
    for i in range(ec_len):
        for b in blocks_e:
            interleaved.append(b[i])

    # Build matrix
    n = ver * 4 + 17
    mat: list[list[int | None]] = [[None] * n for _ in range(n)]
    func = [[False] * n for _ in range(n)]

    def set_func(r: int, c: int, val: int) -> None:
        mat[r][c] = val
        func[r][c] = True

    def place_finder(r0: int, c0: int) -> None:
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = r0 + dr, c0 + dc
                if not (0 <= r < n and 0 <= c < n):
                    continue
                if 0 <= dr <= 6 and 0 <= dc <= 6:
                    on = dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4)
                    set_func(r, c, 1 if on else 0)
                else:
                    set_func(r, c, 0)

    place_finder(0, 0)
    place_finder(0, n - 7)
    place_finder(n - 7, 0)

    # Alignment patterns
    apos = ALIGN_POS[ver]
    for r0 in apos:
        for c0 in apos:
            if func[r0][c0]:
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    on = max(abs(dr), abs(dc)) != 1
                    set_func(r0 + dr, c0 + dc, 1 if on else 0)

    # Timing
    for i in range(8, n - 8):
        if not func[6][i]:
            set_func(6, i, 1 if i % 2 == 0 else 0)
        if not func[i][6]:
            set_func(i, 6, 1 if i % 2 == 0 else 0)

    set_func(4 * ver + 9, 8, 1)  # Dark module

    # Reserve format & version areas
    for i in range(9):
        if i != 6:
            if not func[8][i]:
                set_func(8, i, 0)
            if not func[i][8]:
                set_func(i, 8, 0)
    for i in range(8):
        if not func[8][n - 1 - i]:
            set_func(8, n - 1 - i, 0)
    for i in range(7):
        if not func[n - 1 - i][8]:
            set_func(n - 1 - i, 8, 0)
    if ver >= 7:
        for i in range(6):
            for j in range(3):
                set_func(i, n - 11 + j, 0)
                set_func(n - 11 + j, i, 0)

    # Place data bits
    all_bits: list[int] = []
    for cw in interleaved:
        for i in range(7, -1, -1):
            all_bits.append((cw >> i) & 1)

    bit_idx = 0
    col = n - 1
    up = True
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(n - 1, -1, -1) if up else range(n)
        for r in rows:
            for dc in (0, -1):
                c = col + dc
                if not func[r][c]:
                    b = all_bits[bit_idx] if bit_idx < len(all_bits) else 0
                    bit_idx += 1
                    mat[r][c] = b
        up = not up
        col -= 2

    # Choose best mask among 0..7
    def apply_mask_and_format(mask_id: int) -> list[list[int]]:
        grid = [[0] * n for _ in range(n)]
        for r in range(n):
            for c in range(n):
                v = mat[r][c] or 0
                if not func[r][c]:
                    cond = (
                        (r + c) % 2 == 0 if mask_id == 0 else
                        r % 2 == 0 if mask_id == 1 else
                        c % 3 == 0 if mask_id == 2 else
                        (r + c) % 3 == 0 if mask_id == 3 else
                        ((r // 2) + (c // 3)) % 2 == 0 if mask_id == 4 else
                        ((r * c) % 2 + (r * c) % 3) == 0 if mask_id == 5 else
                        (((r * c) % 2) + ((r * c) % 3)) % 2 == 0 if mask_id == 6 else
                        (((r + c) % 2) + ((r * c) % 3)) % 2 == 0
                    )
                    if cond:
                        v ^= 1
                grid[r][c] = v

        # Format info for ECC-M (00) + mask_id (3 bits)
        fmt_data = (0b00 << 3) | mask_id
        rem = fmt_data << 10
        for i in range(14, 9, -1):
            if (rem >> i) & 1:
                rem ^= 0b10100110111 << (i - 10)
        fmt = ((fmt_data << 10) | rem) ^ 0b101010000010010

        for i in range(6):
            grid[8][i] = (fmt >> (14 - i)) & 1
            grid[n - 1 - i][8] = (fmt >> i) & 1
        grid[8][7] = (fmt >> 8) & 1
        grid[8][8] = (fmt >> 7) & 1
        grid[7][8] = (fmt >> 6) & 1
        for i in range(9, 15):
            grid[14 - i][8] = (fmt >> (14 - i)) & 1
        for i in range(8):
            grid[8][n - 8 + i] = (fmt >> (7 - i)) & 1
        grid[n - 7][8] = 1

        if ver >= 7:
            vrem = ver << 12
            for i in range(17, 11, -1):
                if (vrem >> i) & 1:
                    vrem ^= 0b1111100100101 << (i - 12)
            vbits = (ver << 12) | vrem
            for i in range(18):
                bit = (vbits >> i) & 1
                r, c = i // 3, n - 11 + (i % 3)
                grid[r][c] = bit
                grid[c][r] = bit

        return grid

    def penalty(grid: list[list[int]]) -> int:
        score = 0
        for line in grid:
            run = 1
            for i in range(1, n):
                if line[i] == line[i - 1]:
                    run += 1
                else:
                    if run >= 5:
                        score += run - 2
                    run = 1
            if run >= 5:
                score += run - 2
        for c in range(n):
            run = 1
            for r in range(1, n):
                if grid[r][c] == grid[r - 1][c]:
                    run += 1
                else:
                    if run >= 5:
                        score += run - 2
                    run = 1
            if run >= 5:
                score += run - 2
        for r in range(n - 1):
            for c in range(n - 1):
                s = grid[r][c] + grid[r][c + 1] + grid[r + 1][c] + grid[r + 1][c + 1]
                if s in (0, 4):
                    score += 3
        dark = sum(sum(row) for row in grid)
        pct = dark * 100 // (n * n)
        score += abs(pct - 50) // 5 * 10
        return score

    best_grid = min((apply_mask_and_format(m) for m in range(8)), key=penalty)
    return [[bool(cell) for cell in row] for row in best_grid]


def generate_qr_png(url: str, out_path: Path, size: int = 640) -> None:
    if generate_with_qrcode(url, out_path, size=size):
        return
    matrix = _pure_python_qr_matrix(url)
    border = 3
    m = len(matrix)
    full = m + border * 2
    img = Image.new("RGB", (full, full), (246, 239, 224))
    px = img.load()
    for r in range(m):
        for c in range(m):
            if matrix[r][c]:
                px[c + border, r + border] = (28, 25, 20)
    img = img.resize((size, size), Image.Resampling.NEAREST)
    img.save(out_path, format="PNG")


def main() -> None:
    parser = argparse.ArgumentParser(description="生成在线试玩二维码并刷新 A3 海报")
    parser.add_argument("url", help="在线试玩网址（如 https://username.github.io/repo/）")
    parser.add_argument("--out", default=str(POSTER_DIR / "qr.png"), help="输出二维码 PNG 路径")
    parser.add_argument("--no-render", action="store_true", help="只生成 qr.png，不重新渲染 A3 海报")
    args = parser.parse_args()

    out_path = Path(args.out).resolve()
    generate_qr_png(args.url.strip(), out_path)
    print(f"QR saved: {out_path}")

    if not args.no_render:
        subprocess.run([sys.executable, str(RENDER_SCRIPT)], check=True)


if __name__ == "__main__":
    main()
