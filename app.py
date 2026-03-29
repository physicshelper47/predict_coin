import tkinter as tk
import random
import math
from scipy.stats import binomtest

def flip_coin():
    return random.choice(["H", "T"])

def wilson_ci(k: int, n: int, conf: float = 0.95):
    """
    Wilson score confidence interval for a binomial proportion.
    Returns (low, high). Works well even when n isn't huge.
    """
    if n == 0:
        return (None, None)

    # For 95% CI, z ≈ 1.96. We'll compute z via a constant for simplicity.
    # (If you want other confidence levels, we can compute z from scipy.stats.norm.ppf.)
    z = 1.959963984540054  # 97.5th percentile of standard normal
    phat = k / n

    denom = 1 + (z**2) / n
    center = (phat + (z**2) / (2*n)) / denom
    radius = (z / denom) * math.sqrt((phat*(1 - phat) / n) + (z**2) / (4 * n**2))

    low = max(0.0, center - radius)
    high = min(1.0, center + radius)
    return (low, high)

def ci_verdict(low, high):
    if low is None:
        return "CI: N/A"
    if low > 0.5:
        return "95% verdict: Better than chance ✅"
    if high < 0.5:
        return "95% verdict: Worse than chance ❌"
    return "95% verdict: Inconclusive 🤷"

class CoinFlipApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Coin Flip Prediction Test (with Confidence Interval)")
        self.root.geometry("600x460")

        self.total = 0
        self.correct = 0

        self.status = tk.StringVar(value="Predict Heads or Tails.")
        self.stats = tk.StringVar(value="Correct: 0 | Total: 0 | Accuracy: 0.000")
        self.pvalue_line = tk.StringVar(value="p-value: N/A (need 20+ flips)")
        self.ci_line = tk.StringVar(value="95% CI: N/A")
        self.verdict_line = tk.StringVar(value="Verdict: waiting for data…")
        self.tip_line = tk.StringVar(value="Tip: do 100+ flips. Small samples lie.")

        title = tk.Label(root, text="🪙 Can you beat 50/50 guessing?", font=("Arial", 18, "bold"))
        title.pack(pady=10)

        subtitle = tk.Label(root, text="You must predict BEFORE the coin flips.", font=("Arial", 11))
        subtitle.pack(pady=2)

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=12)

        tk.Button(btn_frame, text="Predict HEADS", width=18,
                  command=lambda: self.predict("H")).pack(side="left", padx=8)
        tk.Button(btn_frame, text="Predict TAILS", width=18,
                  command=lambda: self.predict("T")).pack(side="left", padx=8)

        tk.Label(root, textvariable=self.status, font=("Arial", 12)).pack(pady=10)
        tk.Label(root, textvariable=self.stats, font=("Arial", 11)).pack(pady=2)

        tk.Label(root, textvariable=self.ci_line, font=("Arial", 12, "bold")).pack(pady=6)
        tk.Label(root, textvariable=self.verdict_line, font=("Arial", 12, "bold")).pack(pady=4)
        tk.Label(root, textvariable=self.pvalue_line, font=("Arial", 10)).pack(pady=2)
        tk.Label(root, textvariable=self.tip_line, font=("Arial", 10), wraplength=560, justify="center").pack(pady=8)

        bottom = tk.Frame(root)
        bottom.pack(pady=12)

        tk.Button(bottom, text="Reset", width=10, command=self.reset).pack(side="left", padx=6)
        tk.Button(bottom, text="Quit", width=10, command=root.destroy).pack(side="left", padx=6)

        foot = tk.Label(
            root,
            text="CI answers: 'What accuracy range fits this data?'  p-value answers: 'How weird is this if you're guessing?'",
            font=("Arial", 9),
            wraplength=560,
            justify="center"
        )
        foot.pack(pady=8)

    def predict(self, guess):
        result = flip_coin()
        self.total += 1

        if guess == result:
            self.correct += 1
            self.status.set(f"You predicted {guess}. Coin: {result} ✅")
        else:
            self.status.set(f"You predicted {guess}. Coin: {result} ❌")

        acc = self.correct / self.total
        self.stats.set(f"Correct: {self.correct} | Total: {self.total} | Accuracy: {acc:.3f}")

        self.update_stats()

    def update_stats(self):
        # Confidence interval (show ASAP)
        low, high = wilson_ci(self.correct, self.total, 0.95)
        if low is None:
            self.ci_line.set("95% CI: N/A")
            self.verdict_line.set("Verdict: waiting for data…")
        else:
            self.ci_line.set(f"95% CI for true accuracy: [{low:.3f}, {high:.3f}]")
            self.verdict_line.set(ci_verdict(low, high))

        # p-value (start after some data)
        if self.total < 20:
            self.pvalue_line.set("p-value: N/A (need 20+ flips)")
            return

        test = binomtest(self.correct, self.total, 0.5, alternative="greater")
        self.pvalue_line.set(f"p-value (vs 50% guessing): {test.pvalue:.6f}")

        # Tips based on sample size
        if self.total < 100:
            self.tip_line.set("Tip: under 100 flips, results bounce around a lot. Keep going.")
        else:
            self.tip_line.set("Tip: now the numbers start to mean something. Repeat sessions to confirm.")

    def reset(self):
        self.total = 0
        self.correct = 0
        self.status.set("Predict Heads or Tails.")
        self.stats.set("Correct: 0 | Total: 0 | Accuracy: 0.000")
        self.pvalue_line.set("p-value: N/A (need 20+ flips)")
        self.ci_line.set("95% CI: N/A")
        self.verdict_line.set("Verdict: waiting for data…")
        self.tip_line.set("Tip: do 100+ flips. Small samples lie.")

if __name__ == "__main__":
    root = tk.Tk()
    app = CoinFlipApp(root)
    root.mainloop()
