"""
S.P.I.D.E.R. main.py — Application entry point (Phase 3).

Usage
─────
  python main.py                  — Start interactive CLI
  python main.py --version        — Print version
  python main.py --status         — System status
  python main.py --test           — Full self-test suite
  python main.py --neural-lab     — Enter Neural Development Lab
  python main.py --run-experiment <name>  — Run one neural experiment directly
      names: xor | sine | circles | multiclass | all | all --quick
"""

import sys
import os

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)


def _print_version() -> None:
    from config import VERSION, PROJECT_NAME, FULL_NAME
    print(f"{PROJECT_NAME} v{VERSION}")
    print(FULL_NAME)


def _print_status() -> None:
    from engines.standalone import StandaloneEngine
    engine = StandaloneEngine()
    print(engine.process("status"))
    engine.shutdown()


def _run_self_test() -> None:
    print("Running S.P.I.D.E.R. self-test…\n")
    failures: list = []

    def check(label: str, condition: bool, detail: str = "") -> None:
        icon = "✅" if condition else "❌"
        print(f"  {icon}  {label}")
        if not condition:
            failures.append(f"{label}: {detail}")

    # ── 1. Config ─────────────────────────────────────────────────────────────
    try:
        from config import VERSION, DATA_DIR, FEATURES, NEURAL_MODELS_DIR
        check("Config v0.3.0",           VERSION == "0.3.0", f"got {VERSION}")
        check("Data dir exists",         DATA_DIR.exists())
        check("neural_lab flag enabled", FEATURES.get("neural_lab") is True)
        check("Neural models dir",       NEURAL_MODELS_DIR.exists())
    except Exception as e:
        check("Config", False, str(e))

    # ── 2. Memory ─────────────────────────────────────────────────────────────
    try:
        from memory.memory_manager import MemoryManager
        mm = MemoryManager()
        mm.add_message("user", "test")
        mid = mm.remember("k", "v")
        check("MemoryManager", mid is not None)
        mm.forget(mid)
        mm.close()
    except Exception as e:
        check("MemoryManager", False, str(e))

    # ── 3. Intent classifier ──────────────────────────────────────────────────
    try:
        from intelligence.intent import IntentClassifier
        clf = IntentClassifier()
        cases = [
            ("hello",                                   "greeting"),
            ("calculate sqrt(16)",                      "math_expression"),
            ("write a Python function",                 "code_write"),
            ("compare Python and JavaScript",           "compare"),
        ]
        for text, expected in cases:
            r = clf.classify(text)
            check(f"Intent {expected!r}", r.intent == expected, f"got {r.intent!r}")
    except Exception as e:
        check("IntentClassifier", False, str(e))

    # ── 4. StandaloneEngine ───────────────────────────────────────────────────
    try:
        from engines.standalone import StandaloneEngine
        eng = StandaloneEngine()
        check("Math 6*7=42",        "42" in eng.process("calculate 6 * 7"))
        check("Math sqrt(144)=12",  "12" in eng.process("calculate sqrt(144)"))
        check("Math 2^10=1024",     "1024" in eng.process("calculate 2^10"))
        eng.shutdown()
    except Exception as e:
        check("StandaloneEngine", False, str(e))

    # ── 5. Neural Lab — Activations ───────────────────────────────────────────
    try:
        import numpy as np
        from neural_lab.activations import ReLU, Sigmoid, Tanh, Softmax, get_activation

        z = np.array([-2.0, 0.0, 2.0])

        relu = ReLU()
        check("ReLU forward",    np.allclose(relu.forward(z), [0, 0, 2]))
        check("ReLU backward",   np.allclose(relu.backward(z), [0, 0, 1]))

        sig = Sigmoid()
        s   = sig.forward(z)
        check("Sigmoid range",   bool(np.all((s > 0) & (s < 1))))

        tanh = Tanh()
        t    = tanh.forward(z)
        check("Tanh range",      bool(np.all(np.abs(t) < 1.0)))

        sm = Softmax()
        probs = sm.forward(np.array([1.0, 2.0, 3.0]))
        check("Softmax sums to 1", abs(probs.sum() - 1.0) < 1e-9)

        act = get_activation("leaky_relu")
        check("get_activation registry", act is not None)

    except Exception as e:
        check("Activations", False, str(e))

    # ── 6. Neural Lab — Losses ────────────────────────────────────────────────
    try:
        import numpy as np
        from neural_lab.losses import MSE, BinaryCrossEntropy, CategoricalCrossEntropy

        y_pred = np.array([[0.9], [0.1], [0.8]])
        y_true = np.array([[1.0], [0.0], [1.0]])

        mse = MSE()
        check("MSE compute > 0",    mse.compute(y_pred, y_true) > 0)
        check("MSE gradient shape", mse.gradient(y_pred, y_true).shape == y_pred.shape)

        bce = BinaryCrossEntropy()
        check("BCE compute > 0",    bce.compute(y_pred, y_true) > 0)

        yp3 = np.array([[0.7, 0.2, 0.1], [0.1, 0.8, 0.1]])
        yt3 = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
        cce = CategoricalCrossEntropy()
        check("CCE compute > 0",    cce.compute(yp3, yt3) > 0)
        g   = cce.gradient_with_softmax(yp3, yt3)
        check("CCE+softmax grad shape", g.shape == yp3.shape)

    except Exception as e:
        check("Losses", False, str(e))

    # ── 7. Neural Lab — Layers ────────────────────────────────────────────────
    try:
        import numpy as np
        from neural_lab.layers import Dense, Dropout

        d  = Dense(3, 4, activation="relu", seed=42)
        X  = np.random.default_rng(0).random((5, 3))
        out = d.forward(X)
        check("Dense forward shape",   out.shape == (5, 4))
        check("Dense ReLU non-neg",    bool(np.all(out >= 0)))

        delta = np.ones((5, 4))
        dx    = d.backward(delta)
        check("Dense backward shape",  dx.shape == (5, 3))
        check("Dense dW shape",        d.dW.shape == (3, 4))
        check("Dense db shape",        d.db.shape == (4,))

        drop = Dropout(rate=0.5, seed=7)
        out_drop = drop.forward(X, training=True)
        check("Dropout training sparsity", bool(np.any(out_drop == 0)))
        out_infer = drop.forward(X, training=False)
        check("Dropout inference passthrough", np.allclose(out_infer, X))

    except Exception as e:
        check("Layers", False, str(e))

    # ── 8. Neural Lab — NeuralNetwork forward/backward ────────────────────────
    try:
        import numpy as np
        from neural_lab.network import NeuralNetwork
        from neural_lab.layers  import Dense

        net = NeuralNetwork(loss="mse")
        net.add(Dense(2, 4, activation="relu", seed=1))
        net.add(Dense(4, 1, activation="sigmoid", seed=2))

        X = np.array([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]])
        y = np.array([[0.0], [1.0], [1.0], [0.0]])

        y_pred = net.forward(X)
        check("Network forward shape",   y_pred.shape == (4, 1))
        loss   = net.compute_loss(y_pred, y)
        check("Network loss > 0",        loss > 0)
        net.backward(y_pred, y)
        check("Network backward runs",   True)
        summary = net.summary()
        check("Network summary string",  isinstance(summary, str))

    except Exception as e:
        check("NeuralNetwork", False, str(e))

    # ── 9. Neural Lab — Trainer (1 epoch) ────────────────────────────────────
    try:
        import numpy as np
        from neural_lab.network  import NeuralNetwork
        from neural_lab.layers   import Dense
        from neural_lab.trainer  import Trainer, Adam
        from neural_lab.data_utils import make_xor, train_val_split

        X, y = make_xor(n_samples=200, seed=0)
        X_tr, X_v, y_tr, y_v = train_val_split(X, y, val_ratio=0.2)

        net = NeuralNetwork(loss="bce")
        net.add(Dense(2, 8, activation="relu", seed=5))
        net.add(Dense(8, 1, activation="sigmoid", seed=6))

        trainer = Trainer(net, optimiser=Adam(lr=0.01), batch_size=32,
                          patience=5, verbose=0)
        hist = trainer.train(X_tr, y_tr, X_v, y_v, epochs=3)
        check("Trainer 3-epoch history", len(hist["train_loss"]) == 3)
        check("Trainer loss decreasing or stable",
              hist["train_loss"][-1] <= hist["train_loss"][0] * 2)  # loose check

    except Exception as e:
        check("Trainer", False, str(e))

    # ── 10. Neural Lab — Data utils ───────────────────────────────────────────
    try:
        import numpy as np
        from neural_lab.data_utils import (
            train_val_split, MinMaxScaler, StandardScaler,
            one_hot, from_one_hot, make_circles,
        )
        X = np.random.default_rng(0).random((100, 3))
        y = np.arange(100)
        X_tr, X_v, y_tr, y_v = train_val_split(X, y, val_ratio=0.2)
        check("train_val_split sizes",   len(X_tr) == 80 and len(X_v) == 20)

        sc = MinMaxScaler().fit(X_tr)
        Xs = sc.transform(X_tr)
        check("MinMaxScaler range [0,1]", bool(np.all(Xs >= 0) and np.all(Xs <= 1)))

        ss = StandardScaler().fit(X_tr)
        Xz = ss.transform(X_tr)
        check("StandardScaler near-zero mean", abs(Xz.mean()) < 0.1)

        labels = np.array([0, 1, 2, 1])
        oh = one_hot(labels, 3)
        check("one_hot shape",   oh.shape == (4, 3))
        check("one_hot roundtrip", np.allclose(from_one_hot(oh), labels))

    except Exception as e:
        check("DataUtils", False, str(e))

    # ── Summary ───────────────────────────────────────────────────────────────
    print()
    if failures:
        print(f"❌ {len(failures)} test(s) FAILED:")
        for f in failures:
            print(f"   • {f}")
        sys.exit(1)
    else:
        from config import VERSION
        print(f"✅ All tests passed — S.P.I.D.E.R. v{VERSION} is healthy.")
        sys.exit(0)


def main() -> None:
    args = sys.argv[1:]

    if "--version" in args or "-v" in args:
        _print_version()
        return

    if "--status" in args:
        _print_status()
        return

    if "--test" in args:
        _run_self_test()
        return

    if "--neural-lab" in args:
        from neural_lab.lab_cli import run_lab
        run_lab()
        return

    if "--run-experiment" in args:
        idx  = args.index("--run-experiment")
        rest = args[idx + 1:]
        if not rest:
            print("Usage: python main.py --run-experiment <xor|sine|circles|multiclass|all>")
            sys.exit(1)
        name  = rest[0]
        quick = "--quick" in rest
        from neural_lab import experiments as exp
        dispatch = {
            "xor":        exp.run_xor,
            "sine":       exp.run_sine,
            "circles":    exp.run_circles,
            "multiclass": exp.run_multiclass,
        }
        if name == "all":
            exp.run_all(quick=quick)
        elif name in dispatch:
            dispatch[name]()
        else:
            print(f"Unknown experiment: {name}")
            sys.exit(1)
        return

    # Default: interactive CLI
    from cli import CLI
    CLI().run()


if __name__ == "__main__":
    main()
