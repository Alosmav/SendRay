"""Pure-Python ISO/IEC 18004 QR Code generator (Versions 1-10, Byte mode, EC Level M)."""

from dataclasses import dataclass
import html as html_utils

# (total_data_codewords, ec_per_block, group1_blocks, group1_data, group2_blocks, group2_data)
_VERSION_M_SPECS: dict[int, tuple[int, int, int, int, int, int]] = {
    1: (16, 10, 1, 16, 0, 0),
    2: (28, 16, 1, 28, 0, 0),
    3: (44, 26, 1, 44, 0, 0),
    4: (64, 18, 2, 32, 0, 0),
    5: (86, 24, 2, 43, 0, 0),
    6: (108, 16, 4, 27, 0, 0),
    7: (124, 18, 4, 31, 0, 0),
    8: (154, 22, 2, 38, 2, 39),
    9: (182, 22, 3, 36, 2, 37),
    10: (216, 26, 4, 43, 1, 44),
}

_ALIGNMENT_CENTERS: dict[int, tuple[int, ...]] = {
    1: (),
    2: (6, 18),
    3: (6, 22),
    4: (6, 26),
    5: (6, 30),
    6: (6, 34),
    7: (6, 22, 38),
    8: (6, 24, 42),
    9: (6, 26, 46),
    10: (6, 28, 50),
}

_REMAINDER_BITS: dict[int, int] = {
    1: 0, 2: 7, 3: 7, 4: 7, 5: 7, 6: 7, 7: 0, 8: 0, 9: 0, 10: 0,
}

# Precomputed GF(256) exp/log tables with primitive polynomial 0x11D
_GF_EXP = [0] * 512
_GF_LOG = [0] * 256
_x = 1
for _i in range(255):
    _GF_EXP[_i] = _x
    _GF_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _GF_EXP[_i] = _GF_EXP[_i - 255]


def _gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _rs_generator(degree: int) -> list[int]:
    poly = [1]
    for i in range(degree):
        root = _GF_EXP[i]
        next_poly = [0] * (len(poly) + 1)
        for j, coeff in enumerate(poly):
            next_poly[j] ^= coeff
            next_poly[j + 1] ^= _gf_mul(coeff, root)
        poly = next_poly
    return poly


def _rs_remainder(data: list[int], ec_len: int) -> list[int]:
    gen = _rs_generator(ec_len)
    res = list(data) + [0] * ec_len
    for i in range(len(data)):
        factor = res[i]
        if factor != 0:
            for j in range(1, len(gen)):
                res[i + j] ^= _gf_mul(gen[j], factor)
    return res[len(data):]


def _bch_format_info(mask_idx: int) -> int:
    # EC Level M = 0b00
    data = (0b00 << 3) | mask_idx
    rem = data << 10
    for shift in range(4, -1, -1):
        if rem & (1 << (shift + 10)):
            rem ^= 0x537 << shift
    return ((data << 10) | rem) ^ 0x5412


def _bch_version_info(version: int) -> int:
    rem = version << 12
    for shift in range(5, -1, -1):
        if rem & (1 << (shift + 12)):
            rem ^= 0x1F25 << shift
    return (version << 12) | rem


@dataclass
class QRMatrix:
    """Generated QR code matrix where True represents a dark module."""

    version: int
    size: int
    modules: list[list[bool]]

    def to_svg(self, quiet_zone: int = 3, module_px: int = 8) -> str:
        """Render the QR matrix as a standalone crisp SVG image."""
        total = self.size + 2 * quiet_zone
        vb_size = total * module_px
        rects = []
        for r, row in enumerate(self.modules):
            for c, dark in enumerate(row):
                if dark:
                    x = (c + quiet_zone) * module_px
                    y = (r + quiet_zone) * module_px
                    rects.append(f'<rect x="{x}" y="{y}" width="{module_px}" height="{module_px}"/>')
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vb_size} {vb_size}" '
            f'shape-rendering="crispEdges" role="img" aria-label="QR Code">'
            f'<rect width="{vb_size}" height="{vb_size}" fill="#ffffff"/>'
            f'<g fill="#0f172a">{"".join(rects)}</g>'
            f'</svg>'
        )

    def to_terminal_lines(self, quiet_zone: int = 2, ansi: bool = True) -> list[str]:
        """Render a compact terminal QR code using half-block characters."""
        total = self.size + 2 * quiet_zone

        def is_dark(r: int, c: int) -> bool:
            mr = r - quiet_zone
            mc = c - quiet_zone
            if 0 <= mr < self.size and 0 <= mc < self.size:
                return self.modules[mr][mc]
            return False

        lines: list[str] = []
        for r in range(0, total, 2):
            row_chars = []
            for c in range(total):
                top_dark = is_dark(r, c)
                bot_dark = is_dark(r + 1, c) if (r + 1 < total) else False
                if ansi:
                    # Black foreground (30) on bright-white background (107)
                    if top_dark and bot_dark:
                        row_chars.append("\u2588")
                    elif top_dark and not bot_dark:
                        row_chars.append("\u2580")
                    elif not top_dark and bot_dark:
                        row_chars.append("\u2584")
                    else:
                        row_chars.append(" ")
                else:
                    # Fallback for dark terminals without ANSI: draw light modules with █
                    if not top_dark and not bot_dark:
                        row_chars.append("\u2588")
                    elif not top_dark and bot_dark:
                        row_chars.append("\u2580")
                    elif top_dark and not bot_dark:
                        row_chars.append("\u2584")
                    else:
                        row_chars.append(" ")
            line = "".join(row_chars)
            if ansi:
                line = f"\x1b[107;30m{line}\x1b[0m"
            lines.append(line)
        return lines


def encode_qr(text: str) -> QRMatrix:
    """Encode text into a QRMatrix using UTF-8 Byte mode and Error Correction Level M."""
    payload = text.encode("utf-8")
    version = _select_version(len(payload))
    spec = _VERSION_M_SPECS[version]
    total_data_bytes, ec_per_block, g1_blocks, g1_data, g2_blocks, g2_data = spec

    # Build data bit stream
    bits: list[int] = []

    def push_bits(val: int, length: int) -> None:
        for shift in range(length - 1, -1, -1):
            bits.append((val >> shift) & 1)

    push_bits(0b0100, 4)  # Byte mode
    count_bits = 8 if version < 10 else 16
    push_bits(len(payload), count_bits)
    for byte in payload:
        push_bits(byte, 8)

    max_data_bits = total_data_bytes * 8
    terminator_len = min(4, max_data_bits - len(bits))
    push_bits(0, terminator_len)
    while len(bits) % 8 != 0:
        bits.append(0)

    data_bytes = [
        sum(bits[i + j] << (7 - j) for j in range(8))
        for i in range(0, len(bits), 8)
    ]
    pad_cycle = (0xEC, 0x11)
    pad_idx = 0
    while len(data_bytes) < total_data_bytes:
        data_bytes.append(pad_cycle[pad_idx])
        pad_idx ^= 1

    # Split into RS blocks & compute EC
    blocks_data: list[list[int]] = []
    blocks_ec: list[list[int]] = []
    offset = 0
    for count, length in ((g1_blocks, g1_data), (g2_blocks, g2_data)):
        for _ in range(count):
            blk = data_bytes[offset:offset + length]
            offset += length
            blocks_data.append(blk)
            blocks_ec.append(_rs_remainder(blk, ec_per_block))

    # Interleave data then EC codewords
    all_codewords: list[int] = []
    max_data_len = max(len(b) for b in blocks_data)
    for i in range(max_data_len):
        for blk in blocks_data:
            if i < len(blk):
                all_codewords.append(blk[i])
    for i in range(ec_per_block):
        for ec_blk in blocks_ec:
            all_codewords.append(ec_blk[i])

    all_bits: list[int] = []
    for cw in all_codewords:
        for shift in range(7, -1, -1):
            all_bits.append((cw >> shift) & 1)
    all_bits.extend([0] * _REMAINDER_BITS[version])

    size = 17 + 4 * version
    base_modules, is_function = _init_function_patterns(version, size)
    _place_data_bits(base_modules, is_function, all_bits, size)

    # Evaluate all 8 masks and pick lowest penalty
    best_mask = 0
    best_score = None
    best_grid = None
    for mask_idx in range(8):
        grid = [row[:] for row in base_modules]
        _apply_mask(grid, is_function, mask_idx, size)
        _draw_format_bits(grid, mask_idx, size)
        if version >= 7:
            _draw_version_bits(grid, version, size)
        score = _penalty_score(grid, size)
        if best_score is None or score < best_score:
            best_score = score
            best_mask = mask_idx
            best_grid = grid

    assert best_grid is not None
    return QRMatrix(version=version, size=size, modules=best_grid)


def _select_version(byte_len: int) -> int:
    for version in range(1, 11):
        total_data_bytes = _VERSION_M_SPECS[version][0]
        header_bits = 4 + (8 if version < 10 else 16)
        capacity_bytes = (total_data_bytes * 8 - header_bits) // 8
        if byte_len <= capacity_bytes:
            return version
    raise ValueError("URL/text is too long for QR code (max 213 bytes)")


def _init_function_patterns(version: int, size: int) -> tuple[list[list[bool]], list[list[bool]]]:
    modules = [[False] * size for _ in range(size)]
    is_func = [[False] * size for _ in range(size)]

    def set_func(r: int, c: int, val: bool) -> None:
        modules[r][c] = val
        is_func[r][c] = True

    def draw_finder(top: int, left: int) -> None:
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = top + dr, left + dc
                if not (0 <= r < size and 0 <= c < size):
                    continue
                if dr in (-1, 7) or dc in (-1, 7):
                    set_func(r, c, False)
                else:
                    dist = max(abs(dr - 3), abs(dc - 3))
                    set_func(r, c, dist != 2)

    draw_finder(0, 0)
    draw_finder(0, size - 7)
    draw_finder(size - 7, 0)

    # Alignment patterns
    centers = _ALIGNMENT_CENTERS[version]
    for cr in centers:
        for cc in centers:
            if (cr == 6 and cc == 6) or (cr == 6 and cc == size - 7) or (cr == size - 7 and cc == 6):
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    dist = max(abs(dr), abs(dc))
                    set_func(cr + dr, cc + dc, dist != 1)

    # Timing patterns
    for i in range(8, size - 8):
        val = (i % 2 == 0)
        if not is_func[6][i]:
            set_func(6, i, val)
        if not is_func[i][6]:
            set_func(i, 6, val)

    # Dark module
    set_func(size - 8, 8, True)

    # Reserve format info areas
    for i in range(9):
        if i != 6:
            is_func[8][i] = True
            is_func[i][8] = True
    for i in range(8):
        is_func[8][size - 1 - i] = True
    for i in range(7):
        is_func[size - 1 - i][8] = True

    # Reserve version info areas
    if version >= 7:
        for i in range(6):
            for j in range(3):
                is_func[size - 11 + j][i] = True
                is_func[i][size - 11 + j] = True

    return modules, is_func


def _place_data_bits(
    modules: list[list[bool]],
    is_func: list[list[bool]],
    bits: list[int],
    size: int,
) -> None:
    bit_idx = 0
    total_bits = len(bits)
    right = size - 1
    upward = True
    while right >= 1:
        if right == 6:
            right -= 1
        rows = range(size - 1, -1, -1) if upward else range(size)
        for r in rows:
            for c in (right, right - 1):
                if not is_func[r][c]:
                    modules[r][c] = bool(bits[bit_idx]) if bit_idx < total_bits else False
                    bit_idx += 1
        right -= 2
        upward = not upward


def _apply_mask(
    modules: list[list[bool]],
    is_func: list[list[bool]],
    mask_idx: int,
    size: int,
) -> None:
    for r in range(size):
        for c in range(size):
            if is_func[r][c]:
                continue
            invert = False
            if mask_idx == 0:
                invert = (r + c) % 2 == 0
            elif mask_idx == 1:
                invert = r % 2 == 0
            elif mask_idx == 2:
                invert = c % 3 == 0
            elif mask_idx == 3:
                invert = (r + c) % 3 == 0
            elif mask_idx == 4:
                invert = (r // 2 + c // 3) % 2 == 0
            elif mask_idx == 5:
                invert = (r * c) % 2 + (r * c) % 3 == 0
            elif mask_idx == 6:
                invert = ((r * c) % 2 + (r * c) % 3) % 2 == 0
            elif mask_idx == 7:
                invert = ((r + c) % 2 + (r * c) % 3) % 2 == 0
            if invert:
                modules[r][c] = not modules[r][c]


def _draw_format_bits(modules: list[list[bool]], mask_idx: int, size: int) -> None:
    fmt = _bch_format_info(mask_idx)
    # Copy 1: top-left around finder (MSB=14 at (8,0) .. LSB=0 at (0,8))
    tl_coords = (
        (8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
        (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8),
    )
    for idx, (r, c) in enumerate(tl_coords):
        bit = bool((fmt >> (14 - idx)) & 1)
        modules[r][c] = bit

    # Copy 2: bottom-left (14..8) and top-right (7..0)
    for i in range(7):
        modules[size - 1 - i][8] = bool((fmt >> (14 - i)) & 1)
    for i in range(8):
        modules[8][size - 8 + i] = bool((fmt >> (7 - i)) & 1)


def _draw_version_bits(modules: list[list[bool]], version: int, size: int) -> None:
    vbits = _bch_version_info(version)
    for i in range(18):
        bit = bool((vbits >> i) & 1)
        a = size - 11 + (i % 3)
        b = i // 3
        modules[a][b] = bit
        modules[b][a] = bit


def _penalty_score(modules: list[list[bool]], size: int) -> int:
    penalty = 0

    # N1: 5+ consecutive same-color modules in row or column
    for r in range(size):
        run_color = modules[r][0]
        run_len = 1
        for c in range(1, size):
            if modules[r][c] == run_color:
                run_len += 1
            else:
                if run_len >= 5:
                    penalty += 3 + (run_len - 5)
                run_color = modules[r][c]
                run_len = 1
        if run_len >= 5:
            penalty += 3 + (run_len - 5)

    for c in range(size):
        run_color = modules[0][c]
        run_len = 1
        for r in range(1, size):
            if modules[r][c] == run_color:
                run_len += 1
            else:
                if run_len >= 5:
                    penalty += 3 + (run_len - 5)
                run_color = modules[r][c]
                run_len = 1
        if run_len >= 5:
            penalty += 3 + (run_len - 5)

    # N2: 2x2 same-color blocks
    for r in range(size - 1):
        for c in range(size - 1):
            v = modules[r][c]
            if modules[r][c + 1] == v and modules[r + 1][c] == v and modules[r + 1][c + 1] == v:
                penalty += 3

    # N3: finder-like 1:1:3:1:1 patterns
    p1 = (True, False, True, True, True, False, True, False, False, False, False)
    p2 = (False, False, False, False, True, False, True, True, True, False, True)
    for r in range(size):
        row = modules[r]
        for c in range(size - 10):
            sl = tuple(row[c:c + 11])
            if sl == p1 or sl == p2:
                penalty += 40
    for c in range(size):
        col = [modules[r][c] for r in range(size)]
        for r in range(size - 10):
            sl = tuple(col[r:r + 11])
            if sl == p1 or sl == p2:
                penalty += 40

    # N4: dark ratio deviation from 50%
    dark_count = sum(1 for row in modules for cell in row if cell)
    total = size * size
    percent = (dark_count * 100) / total
    k = int(abs(percent - 50) // 5)
    penalty += k * 10

    return penalty
