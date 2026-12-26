const P = {
    su: 6,
    walk: .9,
    back: .63,
    whiff: 18,
    react: 10,
    busy: 18,
    swing: .4,
    sloppy: 0,
    late: .4,
    miss: 0,
    act: 3,
    recHit: 20,
    recGuard: 18,
    recBreak: 8,
    guard: 16,
    push: 22,
    brk: 74,
    clash: 24,
    reach: 42,
    ext: 22,
    pre: 3,
    hurt: 12,
    pun: .6,
    body: 22,
    L: 24,
    R: 196,
    win: 3
};

const LEVELS = {
    easy: {
        pun: .2,
        late: .6,
        miss: 9,
        react: 16,
        busy: 24,
        swing: .3,
        sloppy: .1
    },
    mid: {
        pun: .35,
        late: .5,
        miss: 6.5,
        react: 10,
        busy: 20,
        swing: .4,
        sloppy: .05
    },
    hard: {
        pun: .6,
        late: .4,
        miss: 4,
        react: 10,
        busy: 18,
        swing: .5,
        sloppy: 0
    }
};

function newMatch() {
    return {
        a: mk(1),
        b: mk(-1),
        sa: 0,
        sb: 0,
        ph: "ready",
        pt: 0,
        ev: [],
        n: 0
    };
}

function mk(f) {
    return {
        f: f,
        x: f > 0 ? 70 : 150,
        st: "free",
        t: 0,
        mv: 0,
        buf: 0,
        done: false,
        id: 0,
        wt: 0
    };
}

function resetPos(S) {
    const a = S.a.id, b = S.b.id;
    S.a = mk(1);
    S.b = mk(-1);
    S.a.id = a;
    S.b.id = b;
}

const atWall = u => u.f > 0 ? u.x <= P.L + 3 : u.x >= P.R - 3;

const nearWall = u => u.f > 0 ? u.x - P.push <= P.L : u.x + P.push >= P.R;

const clampX = u => {
    u.x = Math.max(P.L, Math.min(P.R, u.x));
};

const hurtExt = u => u.st === "atk" && !u.done && u.t >= Math.min(P.pre, P.su) && u.t < P.su + P.act + P.hurt ? P.ext : 0;

const isActive = u => u.st === "atk" && !u.done && u.t >= P.su && u.t < P.su + P.act;

function act(u, inp) {
    if (inp.atk) u.buf = 7; else if (u.buf) u.buf--;
    u.mv = 0;
    if (u.st === "free") {
        if (u.buf) {
            u.st = "atk";
            u.t = 0;
            u.done = false;
            u.end = P.su + P.act + P.whiff;
            u.buf = 0;
            u.id++;
            return "swing";
        }
        u.mv = inp.mv;
        u.x += u.f * (inp.mv > 0 ? P.walk : inp.mv < 0 ? -P.back : 0);
        u.wt += inp.mv;
        clampX(u);
    } else {
        u.t++;
        if (u.t >= u.end) {
            u.st = "free";
            u.t = 0;
        }
    }
}

const stun = (u, st, n) => {
    u.st = st;
    u.t = 0;
    u.end = n;
    u.buf = 0;
};

function step(S, ia, ib) {
    S.ev = [];
    S.n++;
    S.pt++;
    const {a: a, b: b} = S;
    if (S.ph === "ready") {
        if (S.pt >= 60) {
            S.ph = "play";
            S.pt = 0;
            S.ev.push([ "go" ]);
        }
        return;
    }
    if (S.ph === "point") {
        if (S.pt >= S.pl) {
            if (S.sa >= P.win || S.sb >= P.win) S.ph = "over"; else {
                resetPos(S);
                S.ph = "ready";
            }
            S.pt = 0;
        }
        return;
    }
    if (S.ph === "over") return;
    for (const [u, i, w] of [ [ a, ia, "a" ], [ b, ib, "b" ] ]) if (act(u, i) === "swing") S.ev.push([ "swing", w ]);
    const over = P.body - (b.x - a.x);
    if (over > 0) {
        a.x -= over / 2;
        b.x += over / 2;
        clampX(a);
        clampX(b);
        if (b.x - a.x < P.body) {
            if (a.x <= P.L) b.x = a.x + P.body; else a.x = b.x - P.body;
        }
    }
    const d0 = b.x - a.x, A = isActive(a) && d0 <= P.reach + hurtExt(b), B = isActive(b) && d0 <= P.reach + hurtExt(a);
    if (A && B) {
        for (const u of [ a, b ]) {
            stun(u, "clash", P.clash);
            u.x -= u.f * 12;
            clampX(u);
        }
        S.ev.push([ "clash" ]);
        return;
    }
    if (!A && !B) return;
    const [o, d, oi, w] = A ? [ a, b, ib, "a" ] : [ b, a, ia, "b" ];
    o.done = true;
    if (d.st === "free" && oi.mv < 0 || d.st === "guard") {
        if (nearWall(d)) {
            stun(d, "brk", P.brk);
            d.x -= d.f * P.push;
            clampX(d);
            o.end = o.t + P.recBreak;
            S.ev.push([ "break", w ]);
        } else {
            stun(d, "guard", P.guard);
            d.x -= d.f * P.push;
            clampX(d);
            o.end = o.t + P.recGuard;
            S.ev.push([ "guard", w ]);
        }
    } else {
        const why = d.st === "brk" ? "brk" : d.st === "atk" ? d.t >= P.su + P.act ? "whiff" : "counter" : "";
        stun(d, "hit", 999);
        o.end = o.t + P.recHit;
        w === "a" ? S.sa++ : S.sb++;
        S.ph = "point";
        S.pt = 0;
        S.pl = why === "whiff" || why === "counter" ? 135 : 100;
        S.ev.push([ "hit", w, why ]);
    }
}

const gauss = r => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(6.2832 * r());

function mkAI(rnd = Math.random) {
    return {
        h: [],
        seen: -1,
        pun: false,
        late: 0,
        fear: .4,
        T: null,
        until: 0,
        rest: 0,
        eyeAt: 0,
        err: 0,
        errW: 0,
        my: -1,
        ph: "",
        rnd: rnd
    };
}

function think(m, S, me, op) {
    m.h.push({
        x: op.x,
        mv: op.st === "free" ? op.mv : 0,
        st: op.st,
        t: op.t,
        id: op.id,
        done: op.done
    });
    if (m.h.length > 60) m.h.shift();
    const out = {
        mv: 0,
        atk: false
    }, r = m.rnd, add = v => {
        m.fear = Math.max(.05, Math.min(1, m.fear + v));
    };
    if (S.ph !== "play") {
        if (m.ph === "play") {
            if (me.st === "hit") add(.25); else if (op.st === "hit") add(-.3);
        }
        m.ph = S.ph;
        m.h.length = 0;
        m.T = null;
        m.rest = 0;
        m.late = 0;
        m.eyeAt = 0;
        return out;
    }
    m.ph = "play";
    m.fear += (.35 - m.fear) * .002;
    if (me.st === "atk" && me.id !== m.my && (me.done || me.t > P.su + P.act)) {
        m.my = me.id;
        if (!me.done) add(.22);
    }
    if (me.st !== "free") {
        m.T = null;
        return out;
    }
    const fwd = m.T != null && !m.rest && m.dir > 0;
    if (S.n >= m.eyeAt) {
        m.eyeAt = S.n + (fwd ? 6 + r() * 10 : 12 + r() * 24);
        m.err = P.miss * (fwd ? .7 : 1) * gauss(r);
        m.errW = P.miss * (r() * 2 - 1);
    }
    const seenX = m.h[Math.max(0, m.h.length - 7)].x, d = Math.max(P.body, Math.abs(me.x - seenX) + m.err), wall = (me.f > 0 ? me.x - P.L : P.R - me.x) + m.errW <= P.push || atWall(me), R = fwd ? P.busy : P.react, s = m.h[Math.max(0, m.h.length - 1 - R)];
    if (s.st === "brk") {
        if (d <= P.reach - 1) out.atk = true; else out.mv = 1;
        return out;
    }
    if (s.st === "atk") {
        if (s.id !== m.seen) {
            m.seen = s.id;
            m.pun = r() < P.pun;
            m.late = !m.pun && r() < P.late ? S.n + Math.max(2, P.act + P.hurt - s.t - R) + Math.floor(r() * 6) : 0;
        }
        const hit = s.t + R + P.su, end = P.su + P.act + P.whiff;
        if (!s.done && m.late) {
            if (d > P.reach + P.ext + 4) m.late = 0; else if (S.n >= m.late) {
                m.late = 0;
                out.atk = true;
                return out;
            } else return out;
        }
        if (!s.done && m.pun) {
            if (d <= P.reach - 1 && hit < end || d <= P.reach + P.ext - 1 && hit < P.su + P.act + P.hurt) {
                out.atk = true;
                return out;
            }
            if (hit + (d - P.reach - P.ext + 1) / P.walk < P.su + P.act + P.hurt || hit + (d - P.reach + 1) / P.walk < end) {
                out.mv = 1;
                return out;
            }
        }
    }
    const brave = P.swing * (1 - .85 * m.fear) * (wall ? 1.8 : 1);
    if (s.mv > 0 && d < P.reach + 10 && S.n >= (m.alert || 0)) {
        m.alert = S.n + 14 + r() * 16;
        if (r() < brave * .8) {
            out.atk = true;
            return out;
        }
        if (!wall && r() < .55) {
            m.T = P.reach + 12 + r() * 22;
            m.dir = -1;
            m.rest = 0;
            m.until = S.n + 6 + r() * 18;
        }
    }
    if (m.rest) {
        if (S.n < m.rest) return out;
        m.rest = 0;
        m.T = null;
    }
    if (m.T == null) {
        if (d <= P.reach + 3 && r() < brave) {
            out.atk = true;
            return out;
        }
        if (d > P.reach + 3 && d < P.reach + 24 && r() < P.sloppy * (1 - m.fear)) {
            out.atk = true;
            return out;
        }
        m.T = P.reach - 2 + 12 * m.fear + gauss(r) * 11 - (wall ? 14 : 0);
        m.dir = m.T < d ? 1 : -1;
        if (wall && m.dir < 0) {
            m.rest = S.n + 3 + r() * 8;
            return out;
        }
        m.until = S.n + 5 + r() * 20 + (d > P.reach + 30 ? 20 : 0);
    }
    if ((m.dir > 0 ? d <= m.T : d >= m.T) || S.n >= m.until || m.dir < 0 && atWall(me)) {
        m.T = null;
        m.rest = S.n + 1 + (r() < .35 ? 0 : r() * 18);
        return out;
    }
    out.mv = m.dir;
    return out;
}

if (typeof module !== "undefined") module.exports = {
    nearWall: nearWall,
    P: P,
    LEVELS: LEVELS,
    newMatch: newMatch,
    mkAI: mkAI,
    think: think,
    step: step,
    atWall: atWall,
    isActive: isActive
};
