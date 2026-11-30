"""Optional strict CPU kernels. Import only through the opt-in proof wrapper.

No fast math, parallel reductions or unchecked BLAS supplies a proof bound.
Approximate pseudoinverses only select finite equation coefficients.
"""
import math

import numpy as np
from numba import njit


@njit(cache=True, inline='always', fastmath=False)
def down(x):
    if math.isnan(x) or x == -np.inf:
        return x
    if x == 0.:
        return -np.int64(1).view(np.float64)
    bits = np.float64(x).view(np.int64)
    bits += -1 if x > 0 else 1
    return np.int64(bits).view(np.float64)


@njit(cache=True, inline='always', fastmath=False)
def up(x):
    if math.isnan(x) or x == np.inf:
        return x
    if x == 0.:
        return np.int64(1).view(np.float64)
    bits = np.float64(x).view(np.int64)
    bits += 1 if x > 0 else -1
    return np.int64(bits).view(np.float64)


@njit(cache=True, inline='always', fastmath=False)
def checked(low, high):
    if not math.isfinite(low) or not math.isfinite(high) or low > high:
        raise ValueError('Nonfinite or reversed compiled interval')
    return low, high


@njit(cache=True, inline='always', fastmath=False)
def add(al, ah, bl, bh):
    return checked(down(al + bl), up(ah + bh))


@njit(cache=True, inline='always', fastmath=False)
def sub(al, ah, bl, bh):
    return add(al, ah, -bh, -bl)


@njit(cache=True, inline='always', fastmath=False)
def mul(al, ah, bl, bh):
    p, q, r, s = al * bl, al * bh, ah * bl, ah * bh
    return checked(down(min(p, q, r, s)), up(max(p, q, r, s)))


@njit(cache=True, inline='always', fastmath=False)
def cmul(c, low, high):
    if c >= 0:
        return checked(down(c * low), up(c * high))
    return checked(down(c * high), up(c * low))


@njit(cache=True, inline='always', fastmath=False)
def square(low, high):
    a, b = low * low, high * high
    lower = 0. if low <= 0 <= high else max(0., down(min(a, b)))
    return checked(lower, up(max(a, b)))


@njit(cache=True, inline='always', fastmath=False)
def divide(al, ah, bl, bh):
    if bl <= 0 <= bh:
        raise ValueError('Compiled divisor crosses zero')
    rl, rh = checked(down(1. / bh), up(1. / bl))
    return mul(al, ah, rl, rh)


@njit(cache=True, fastmath=False)
def tree_sum(low, high, count):
    while count > 1:
        pairs = count // 2
        for i in range(pairs):
            low[i], high[i] = add(low[2 * i], high[2 * i], low[2 * i + 1], high[2 * i + 1])
        if count % 2:
            low[pairs], high[pairs] = low[count - 1], high[count - 1]
        count = pairs + count % 2
    return low[0], high[0]


@njit(cache=True, fastmath=False)
def coefficients(tape, points_low, points_high, k_low, k_high, centers, center):
    opcode, left, right, constants_low, constants_high, outputs, exponents = tape
    n, terms = len(centers), len(exponents)
    low, high = np.empty((2 * n, terms)), np.empty((2 * n, terms))
    zl, zh = np.empty((n, terms)), np.empty((n, terms))
    work_low, work_high = np.empty(len(opcode)), np.empty(len(opcode))
    il, ih = np.empty(15), np.empty(15)
    for point in range(n):
        il[:3], ih[:3] = points_low[point], points_high[point]
        il[3:7], ih[3:7] = k_low, k_high
        il[7:9], ih[7:9] = centers[point], centers[point]
        il[9:15], ih[9:15] = center, center
        for node in range(len(opcode)):
            op, a, b = opcode[node], left[node], right[node]
            if op == 0:
                work_low[node], work_high[node] = il[a], ih[a]
            elif op == 1:
                work_low[node], work_high[node] = constants_low[node], constants_high[node]
            elif op == 2:
                work_low[node], work_high[node] = add(work_low[a], work_high[a], work_low[b], work_high[b])
            elif op == 3:
                work_low[node], work_high[node] = -work_high[a], -work_low[a]
            else:
                work_low[node], work_high[node] = mul(work_low[a], work_high[a], work_low[b], work_high[b])
        for term in range(terms):
            for axis in range(2):
                index = outputs[axis, term]
                low[2 * point + axis, term], high[2 * point + axis, term] = work_low[index], work_high[index]
            index = outputs[2, term]
            zl[point, term], zh[point, term] = work_low[index], work_high[index]
    return low, high, zl, zh


@njit(cache=True, fastmath=False)
def monomials(exponents, low, high, derivative_axis=-1):
    ml, mh = np.empty(len(exponents)), np.empty(len(exponents))
    for term in range(len(exponents)):
        if derivative_axis >= 0 and exponents[term, derivative_axis] == 0:
            ml[term], mh[term] = 0., 0.
            continue
        vl, vh = 1., 1.
        for axis in range(6):
            power = exponents[term, axis] - int(axis == derivative_axis)
            if power == 2:
                a, b = square(low[axis], high[axis])
                vl, vh = mul(vl, vh, a, b)
            elif power == 1:
                vl, vh = mul(vl, vh, low[axis], high[axis])
        if derivative_axis >= 0:
            vl, vh = cmul(float(exponents[term, derivative_axis]), vl, vh)
        ml[term], mh[term] = vl, vh
    return ml, mh


@njit(cache=True, fastmath=False)
def evaluate(cl, ch, exponents, low, high, jacobian=True):
    ml, mh = monomials(exponents, low, high)
    vl, vh = np.empty(len(cl)), np.empty(len(cl))
    jl, jh = np.empty((len(cl), 6)), np.empty((len(cl), 6))
    scratch_l, scratch_h = np.empty(len(exponents)), np.empty(len(exponents))
    for row in range(len(cl)):
        for term in range(len(exponents)):
            scratch_l[term], scratch_h[term] = mul(cl[row, term], ch[row, term], ml[term], mh[term])
        vl[row], vh[row] = tree_sum(scratch_l, scratch_h, len(exponents))
    if jacobian:
        for axis in range(6):
            dl, dh = monomials(exponents, low, high, axis)
            for row in range(len(cl)):
                for term in range(len(exponents)):
                    scratch_l[term], scratch_h[term] = mul(cl[row, term], ch[row, term], dl[term], dh[term])
                jl[row, axis], jh[row, axis] = tree_sum(scratch_l, scratch_h, len(exponents))
    return vl, vh, jl, jh


@njit(cache=True, fastmath=False)
def combine(c, low, high):
    # Explicit strict scalar dots with absolute rounding/underflow allowances.
    # For rounded products p and dot partial sums s, A=fl(sum(abs(p))) bounds
    # every |s| by monotonic rounding. The derived error is bounded by
    # (2*n+4)*epsilon*A + (4*n+4)*eta, including subnormal absolute error.
    count = low.shape[0]
    if count < 1 or count > 1_000_000 or c.shape[1] != count or high.shape != low.shape:
        raise ValueError('Unsupported compiled dot shape/count')
    for row in range(len(c)):
        for i in range(c.shape[1]):
            if not math.isfinite(c[row, i]):
                raise ValueError('Nonfinite compiled dot coefficient')
    for i in range(low.shape[0]):
        for column in range(low.shape[1]):
            checked(low[i, column], high[i, column])
    out_l, out_h = np.empty((len(c), low.shape[1])), np.empty((len(c), low.shape[1]))
    middle, radius = np.empty_like(low), np.empty_like(low)
    absolute_c = np.abs(c)
    for i in range(count):
        for column in range(low.shape[1]):
            m = min(high[i, column], max(low[i, column], low[i, column] / 2. + high[i, column] / 2.))
            r = 0. if low[i, column] == high[i, column] else max(up(m - low[i, column]), up(high[i, column] - m))
            checked(m, m)
            checked(0., r)
            middle[i, column], radius[i, column] = m, r
    factor = float(2 * count + 4) * (2. ** -52)
    absolute_term = float(4 * count + 4) * np.int64(1).view(np.float64)
    centers, absolutes, spreads = np.empty(low.shape[1]), np.empty(low.shape[1]), np.empty(low.shape[1])
    for row in range(len(c)):
        for column in range(low.shape[1]):
            centers[column], absolutes[column], spreads[column] = 0., 0., 0.
        # Columns are independent. Keep every per-column reduction in input
        # order while allowing ordinary SIMD over contiguous output columns.
        for i in range(low.shape[0]):
            value, absolute = c[row, i], absolute_c[row, i]
            for column in range(low.shape[1]):
                product = value * middle[i, column]
                centers[column] += product
                absolutes[column] += abs(product)
                spreads[column] += absolute * radius[i, column]
        for column in range(low.shape[1]):
            center, absolute_center, spread = centers[column], absolutes[column], spreads[column]
            checked(center, center)
            if not math.isfinite(absolute_center) or not math.isfinite(spread):
                raise ValueError('Compiled dot absolute accumulator overflow')
            ecl, ech = cmul(factor, absolute_center, absolute_center)
            center_error = add(ecl, ech, absolute_term, absolute_term)[1]
            erl, erh = cmul(factor, spread, spread)
            spread_error = add(erl, erh, absolute_term, absolute_term)[1]
            total = add(spread, spread, spread_error, spread_error)[1]
            total = add(total, total, center_error, center_error)[1]
            out_l[row, column], out_h[row, column] = checked(down(center - total), up(center + total))
    return out_l, out_h


@njit(cache=True, fastmath=False)
def support(c, zl, zh, radius):
    result = np.empty(len(c))
    sl, sh = np.empty(len(zl)), np.empty(len(zl))
    for row in range(len(c)):
        for i in range(len(zl)):
            a, b = square(c[row, 2 * i], c[row, 2 * i])
            d, e = square(c[row, 2 * i + 1], c[row, 2 * i + 1])
            a, b = add(0., 0., a, b)
            a, b = add(a, b, d, e)
            length = up(math.sqrt(b))
            absolute = max(abs(zl[i]), abs(zh[i]))
            sl[i], sh[i] = cmul(length, absolute, absolute)
        a, b = tree_sum(sl, sh, len(zl))
        a, b = cmul(radius, a, b)
        result[row] = b
    return result


@njit(cache=True, inline='never', fastmath=False)
def pa(a, b):
    return add(a[0], a[1], b[0], b[1])


@njit(cache=True, inline='never', fastmath=False)
def ps(a, b):
    return sub(a[0], a[1], b[0], b[1])


@njit(cache=True, inline='never', fastmath=False)
def pm(a, b):
    return mul(a[0], a[1], b[0], b[1])


@njit(cache=True, inline='never', fastmath=False)
def pc(c, a):
    return cmul(c, a[0], a[1])


@njit(cache=True, inline='never', fastmath=False)
def pn(a):
    return -a[1], -a[0]


@njit(cache=True, inline='never', fastmath=False)
def sq(a):
    return square(a[0], a[1])


@njit(cache=True, inline='never', fastmath=False)
def sum3(a, b, c):
    return pa(pa(a, b), c)


@njit(cache=True, fastmath=False)
def observations(pl, ph, points_l, points_h, kl, kh, pixels, base, need_jac=True):
    x, y, z = (pl[3], ph[3]), (pl[4], ph[4]), (pl[5], ph[5])
    xx, yy, zz, one = sq(x), sq(y), sq(z), (1., 1.)
    matrix = ((ps(ps(pa(one, xx), yy), zz), pc(2., ps(pm(x, y), z)), pc(2., pa(pm(x, z), y))),
              (pc(2., pa(pm(x, y), z)), ps(pa(ps(one, xx), yy), zz), pc(2., ps(pm(y, z), x))),
              (pc(2., ps(pm(x, z), y)), pc(2., pa(pm(y, z), x)), pa(ps(ps(one, xx), yy), zz)))
    derivatives = (((x, y, z), (y, pn(x), pn(one)), (z, one, pn(x))),
                   ((pn(y), x, one), (x, y, z), (pn(one), z, pn(y))),
                   ((pn(z), pn(one), x), (one, pn(z), y), (x, y, z)))
    count = len(points_l)
    fl, fh, zl, zh = np.empty(2 * count), np.empty(2 * count), np.empty(count), np.empty(count)
    jl, jh = np.empty((2 * count, 6)), np.empty((2 * count, 6))
    cams_l, cams_h = np.empty(3), np.empty(3)
    grads_l, grads_h = np.empty((3, 6)), np.empty((3, 6))
    fx, fy, cx, cy = (kl[0], kh[0]), (kl[1], kh[1]), (kl[2], kh[2]), (kl[3], kh[3])
    for p in range(count):
        displacement = (pc(base[0], sub(points_l[p, 0], points_h[p, 0], pl[0], ph[0])),
                        pc(base[1], sub(points_l[p, 1], points_h[p, 1], pl[1], ph[1])),
                        pc(base[2], sub(points_l[p, 2], points_h[p, 2], pl[2], ph[2])))
        for column in range(3):
            sign = 1. if column == 0 else -1.
            c = pc(sign, sum3(pm(matrix[0][column], displacement[0]),
                              pm(matrix[1][column], displacement[1]), pm(matrix[2][column], displacement[2])))
            cams_l[column], cams_h[column] = c
            if need_jac:
                for axis in range(3):
                    grad = pm(pc(-sign * base[axis], matrix[axis][column]), one)
                    grads_l[column, axis], grads_h[column, axis] = grad
                    grad = pc(sign * 2., sum3(pm(derivatives[axis][0][column], displacement[0]),
                                              pm(derivatives[axis][1][column], displacement[1]),
                                              pm(derivatives[axis][2][column], displacement[2])))
                    grads_l[column, axis + 3], grads_h[column, axis + 3] = grad
        cu = ps(cx, (pixels[p, 0], pixels[p, 0]))
        cv = ps(cy, (pixels[p, 1], pixels[p, 1]))
        fl[2 * p], fh[2 * p] = pa(pm(fx, (cams_l[0], cams_h[0])), pm(cu, (cams_l[2], cams_h[2])))
        fl[2 * p + 1], fh[2 * p + 1] = pa(pm(fy, (cams_l[1], cams_h[1])), pm(cv, (cams_l[2], cams_h[2])))
        zl[p], zh[p] = cams_l[2], cams_h[2]
        if need_jac:
            for axis in range(6):
                jl[2 * p, axis], jh[2 * p, axis] = pa(pm(fx, (grads_l[0, axis], grads_h[0, axis])),
                                                       pm(cu, (grads_l[2, axis], grads_h[2, axis])))
                jl[2 * p + 1, axis], jh[2 * p + 1, axis] = pa(pm(fy, (grads_l[1, axis], grads_h[1, axis])),
                                                               pm(cv, (grads_l[2, axis], grads_h[2, axis])))
    return fl, fh, jl, jh, zl, zh


@njit(cache=True, fastmath=False)
def midpoint(low, high):
    return np.minimum(high, np.maximum(low, low / 2. + high / 2.))


@njit(cache=True, fastmath=False)
def contract(pl, ph, points_l, points_h, kl, kh, pixels, base, radius, max_passes):
    low, high = pl.copy(), ph.copy()
    _, _, jl, jh, _, _ = observations(low, high, points_l, points_h, kl, kh, pixels, base)
    c = np.linalg.pinv(jl / 2. + jh / 2.)
    n = len(pixels)
    al, ah = np.empty((2 * n, 7)), np.empty((2 * n, 7))
    sl, sh = np.empty(6), np.empty(6)
    for iteration in range(max_passes):
        fl, fh, jl, jh, zl, zh = observations(low, high, points_l, points_h, kl, kh, pixels, base)
        for p in range(n):
            e = pa(square(fl[2 * p], fh[2 * p]), square(fl[2 * p + 1], fh[2 * p + 1]))
            allowed = pm(square(radius, radius), square(zl[p], zh[p]))
            if zh[p] <= 0 or e[0] > allowed[1]:
                return False, low, high, iteration + 1
        center = midpoint(low, high)
        fl, fh, _, _, _, _ = observations(center, center, points_l, points_h, kl, kh, pixels, base, False)
        al[:, 0], ah[:, 0], al[:, 1:], ah[:, 1:] = fl, fh, jl, jh
        bl, bh = combine(c, al, ah)
        noise = support(c, zl, zh, radius)
        dl, dh = np.empty(6), np.empty(6)
        for axis in range(6):
            dl[axis], dh[axis] = sub(low[axis], high[axis], center[axis], center[axis])
        next_l, next_h = low.copy(), high.copy()
        for axis in range(6):
            for other in range(6):
                sl[other], sh[other] = mul(bl[axis, other + 1], bh[axis, other + 1], dl[other], dh[other])
            total = tree_sum(sl, sh, 6)
            total = pa(pa((bl[axis, 0], bh[axis, 0]), total), (-noise[axis], noise[axis]))
            if total[0] > 0 or total[1] < 0:
                return False, low, high, iteration + 1
            diagonal = bl[axis, axis + 1], bh[axis, axis + 1]
            if diagonal[0] <= 0 <= diagonal[1]:
                continue
            for other in range(6):
                sl[other], sh[other] = mul(bl[axis, other + 1], bh[axis, other + 1], dl[other], dh[other])
            sl[axis], sh[axis] = 0., 0.
            off = tree_sum(sl, sh, 6)
            value = ps(pa(pn((bl[axis, 0], bh[axis, 0])), (-noise[axis], noise[axis])), off)
            value = divide(value[0], value[1], diagonal[0], diagonal[1])
            value = pa((center[axis], center[axis]), value)
            next_l[axis], next_h[axis] = max(low[axis], value[0]), min(high[axis], value[1])
            if next_l[axis] > next_h[axis]:
                return False, low, high, iteration + 1
        stable = np.array_equal(low, next_l) and np.array_equal(high, next_h)
        low, high = next_l, next_h
        if stable:
            return True, low, high, iteration + 1
    return True, low, high, max_passes


@njit(cache=True, fastmath=False)
def direction_norm_lower(direction):
    sl, sh = np.empty(3), np.empty(3)
    for i in range(3):
        sl[i], sh[i] = square(direction[i], direction[i])
    a, _ = tree_sum(sl, sh, 3)
    if a <= 0:
        raise ValueError('Compiled direction norm not positive')
    return down(math.sqrt(a))


@njit(cache=True, fastmath=False)
def radii(tape, low, high, points_l, points_h, kl, kh, pixels, base, radius, directions4, directions6, weights):
    center = midpoint(low, high)
    fl, fh, _, _, _, _ = observations(center, center, points_l, points_h, kl, kh, pixels, base, False)
    _, _, jl, jh, zl, zh = observations(low, high, points_l, points_h, kl, kh, pixels, base)
    d = len(directions4)
    target = np.zeros((2 * d, 6))
    target[:d, :3], target[d:, 3:] = directions4, directions4
    c = target @ np.linalg.pinv(jl / 2. + jh / 2.)
    al, ah = np.empty((len(fl), 7)), np.empty((len(fl), 7))
    al[:, 0], ah[:, 0], al[:, 1:], ah[:, 1:] = fl, fh, jl, jh
    bl, bh = combine(c, al, ah)
    noise = support(c, zl, zh, radius)
    dl, dh = np.empty(6), np.empty(6)
    for axis in range(6):
        dl[axis], dh[axis] = sub(low[axis], high[axis], center[axis], center[axis])
    sl, sh = np.empty(6), np.empty(6)
    t, a = 0., 0.
    for row in range(2 * d):
        for axis in range(6):
            slope = sub(bl[row, axis + 1], bh[row, axis + 1], target[row, axis], target[row, axis])
            sl[axis], sh[axis] = mul(slope[0], slope[1], dl[axis], dh[axis])
        rem = tree_sum(sl, sh, 6)
        value = ps(pa(pn((bl[row, 0], bh[row, 0])), (-noise[row], noise[row])), rem)
        norm = direction_norm_lower(directions4[row % d])
        value = divide(value[0], value[1], norm, norm)
        value = divide(value[0], value[1], 15. / 16., 15. / 16.)
        if row < d:
            t = max(t, value[1])
        else:
            a = max(a, value[1])
    a = cmul(2., a, a)[1]
    if weights.shape[1] != len(fl):
        return t, a, -1.
    cl, ch, _, _ = coefficients(tape, points_l, points_h, kl, kh, pixels, center)
    combined_l, combined_h = combine(weights, cl, ch)
    exponents = tape[6]
    for term in range(len(exponents)):
        if np.sum(exponents[term]) == 1:
            axis = np.argmax(exponents[term])
            for row in range(len(weights)):
                w = directions6[row, axis - 3] if axis >= 3 else 0.
                combined_l[row, term], combined_h[row, term] = sub(combined_l[row, term], combined_h[row, term], w, w)
    residual_l, residual_h, _, _ = evaluate(combined_l, combined_h, exponents, dl, dh, False)
    noise = support(weights, zl, zh, radius)
    cosine = ps((1., 1.), divide(1., 1., 144., 144.))[0]
    refined = 0.
    for row in range(len(weights)):
        value = pa(pn((residual_l[row], residual_h[row])), (-noise[row], noise[row]))
        norm = direction_norm_lower(directions6[row])
        value = divide(value[0], value[1], norm, norm)
        value = divide(value[0], value[1], cosine, cosine)
        refined = max(refined, value[1])
    return t, a, cmul(2., refined, refined)[1]


@njit(cache=True, fastmath=False)
def arithmetic_ready(one, half_ulp, eta):
    """Reject non-nearest rounding or flushed subnormals in the calling thread."""
    twice_eta = np.int64(2).view(np.float64)
    two_ulps = np.int64(np.float64(one).view(np.int64) + 2).view(np.float64)
    return (one + half_ulp == one and -one - half_ulp == -one
            and one + 3. * half_ulp == two_ulps and -one - 3. * half_ulp == -two_ulps
            and eta * 2. == twice_eta)
