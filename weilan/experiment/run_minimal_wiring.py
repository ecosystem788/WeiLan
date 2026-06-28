"""Minimal wiring experiment runner.

Generates a synthetic occurrence stream with a known polysemous surface
and feeds it through the MinimalWiringEngine to observe whether:
1. The kernel detects oligopoly when one sense dominates
2. Collapse triggers when the dominant sense becomes monopolistic
3. Regroup produces differentiated child carriers with trace
4. The system stays "alive" (event-driven reorganization + self-readout convergence)

Usage: python -m weilan.experiment.run_minimal_wiring
"""

import random
from weilan.experiment import MinimalWiringEngine


# ── Synthetic corpus: "苹果" has two senses ─────────────────────────────

# Sense A: 苹果 = fruit
FRUIT_SENTENCES = [
    "苹果 很甜 我 喜欢 吃 水果",
    "苹果 富含 维生素 是 健康 水果",
    "这个 苹果 又红 又大 看起来 好吃",
    "果园 里 的 苹果 树 结满 果实",
    "苹果 和 梨 都 是 常见 水果",
    "每天 吃 一个 苹果 对 身体 好",
    "苹果 汁 是 我 最 喜欢 的 饮料",
    "红富士 苹果 特别 甜",
    "苹果 削皮 后 切块 做 沙拉",
    "秋天 是 苹果 丰收 的 季节",
    "苹果 含有 丰富 的 膳食纤维",
    "我 买 了 一箱 新鲜 苹果",
    "苹果 派 需要 用 酸甜 的 苹果",
    "青苹果 比 红苹果 更 酸",
    "苹果 可以 做 成果酱 保存",
]

# Sense B: 苹果 = company/brand
COMPANY_SENTENCES = [
    "苹果 公司 发布 了 新款 iPhone",
    "苹果 的 股票 今天 涨 了 很多",
    "苹果 总部 在 加州 库比蒂诺",
    "苹果 的 CEO 是 Tim Cook",
    "苹果 推出 了 新 的 操作系统",
    "苹果 商店 里 可以 体验 新产品",
    "苹果 的 生态系统 很 封闭",
    "苹果 和 三星 一直 有 专利 纠纷",
    "苹果 的 市值 超过 了 万亿",
    "苹果 开发者 大会 每年 六月 举行",
    "苹果 芯片 性能 越来越 强",
    "苹果 的 广告 设计 非常 出色",
    "苹果 应用商店 抽成 比例 很 高",
    "苹果 的 隐私 政策 比较 严格",
    "苹果 新产品 发布会 引发 关注",
]

# Neutral / mixed context sentences (appear later in the stream)
MIXED_SENTENCES = [
    "苹果 是 我 最 喜欢 的 品牌 也 是 我 最 喜欢 的 水果",
    "用 苹果 手机 拍 苹果 的 照片",
    "苹果 公司 的 logo 是 一个 被 咬 的 苹果",
    "我 一边 吃 苹果 一边 看 苹果 的 新闻",
    "苹果 产品 和 苹果 水果 都 很 贵",
]


def generate_stream(seed: int = 42) -> list:
    """Generate a controlled occurrence stream.

    Phase 1 (frame 0-49): mostly fruit → fruit sense dominates
    Phase 2 (frame 50-99): company sentences enter → second sense grows
    Phase 3 (frame 100-119): mixed → pressure on the boundary
    """
    rng = random.Random(seed)
    stream = []

    # Phase 1: fruit dominance
    for i in range(50):
        sentence = rng.choice(FRUIT_SENTENCES)
        stream.append((sentence, i))

    # Phase 2: company enters, fruit continues
    for i in range(50, 100):
        if rng.random() < 0.6:
            sentence = rng.choice(COMPANY_SENTENCES)
        else:
            sentence = rng.choice(FRUIT_SENTENCES)
        stream.append((sentence, i))

    # Phase 3: mixed pressure
    for i in range(100, 120):
        sentence = rng.choice(MIXED_SENTENCES + COMPANY_SENTENCES + FRUIT_SENTENCES)
        stream.append((sentence, i))

    return stream


def run_experiment(seed: int = 42):
    """Run the minimal wiring experiment and print results."""
    print("=" * 60)
    print("微澜 Minimal Wiring Experiment")
    print("Target surface: 苹果 (fruit vs company)")
    print("=" * 60)
    print()

    engine = MinimalWiringEngine(
        target_surfaces=["苹果"],
        seed=seed,
    )

    stream = generate_stream(seed)
    collapse_events = []

    for sentence, frame_index in stream:
        records = engine.feed_sentence(sentence, frame_index)
        for r in records:
            if r.collapse_happened:
                collapse_events.append(r)
                print(f"  ⚡ COLLAPSE at step {r.kernel_step_index}: "
                      f"{r.collapsed_key} → clusters={r.cluster_count}")

    print()
    print(engine.summary())

    # ── Analysis ──
    print()
    print("═══ Analysis ═══")

    # 1. Did clusters differentiate by sense?
    clusters = engine.clusterer.clusters.get("苹果", [])
    print(f"\n1. Cluster count: {len(clusters)}")
    for c in clusters:
        # Check what contexts each cluster absorbed
        fruit_tokens = {"甜", "水果", "维生素", "吃", "果园", "丰收", "沙拉", "果汁"}
        company_tokens = {"公司", "iPhone", "股票", "CEO", "生态", "市值", "芯片", "商店"}
        fruit_count = sum(c.context_bag.get(t, 0) for t in fruit_tokens)
        company_count = sum(c.context_bag.get(t, 0) for t in company_tokens)
        label = "fruit" if fruit_count > company_count else (
            "company" if company_count > fruit_count else "mixed"
        )
        print(f"   {c.cluster_id}: size={c.size}, sense={label}, "
              f"fruit_ctx={fruit_count}, company_ctx={company_count}")

    # 2. Did kernel detect oligopoly?
    print(f"\n2. Collapse events: {len(collapse_events)}")
    if collapse_events:
        for e in collapse_events:
            print(f"   step {e.kernel_step_index}: {e.collapsed_key}")
    else:
        print("   (none — kernel did not trigger collapse)")

    # 3. Conservation check
    conserved = sum(1 for r in engine.history if r.q_conserved)
    total = len(engine.history)
    print(f"\n3. Q conservation: {conserved}/{total} "
          f"({'PASS' if conserved == total else 'FAIL'})")

    # 4. Entropy trajectory
    if engine.history:
        early_entropy = engine.history[10].entropy if len(engine.history) > 10 else 0
        late_entropy = engine.history[-1].entropy
        print(f"\n4. Entropy: early={early_entropy:.3f} → late={late_entropy:.3f} "
              f"({'↑ growing' if late_entropy > early_entropy else '↓ shrinking or flat'})")

    # 5. Self readout
    print(f"\n5. Self snapshot:")
    print(engine.read_self().summary())

    print()
    print("═══ Experiment complete ═══")


if __name__ == "__main__":
    run_experiment()
