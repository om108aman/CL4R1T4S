import pandas as pd

df = pd.read_csv("low_latency_indicators.csv")

report = """# Quantitative Trading Research: Near-Zero-Latency Indicators

## Objective
Conduct deep research to identify the closest possible indicators to true non-lagging behavior (near-zero-latency or lowest practical latency indicators) for live trading.

---

## 1. Top 20 Near-Zero-Latency Indicators (Ranked by Overall Score)

"""

for index, row in df.iterrows():
    report += f"### {index + 1}. {row['Indicator Name']} (Score: {row['Overall Score']})\n"
    report += f"- **Category:** {row['Category']}\n"
    report += f"- **Core Concept:** {row['Core Concept']}\n"
    report += f"- **Purpose:** {row['Purpose']}\n"
    report += f"- **Practical Latency:** {row['Practical Latency']}\n"
    report += f"- **Advantages:** {row['Advantages']}\n"
    report += f"- **Disadvantages:** {row['Disadvantages']}\n"
    report += f"- **Best Market:** {row['Best Market']}\n"
    report += f"- **Original Author:** {row['Original Author']}\n\n"

report += """
---

## 2. Category-wise Ranking

### Noise Filter / Trend
1. Jurik Moving Average (JMA)
2. Arnaud Legoux Moving Average (ALMA)
3. Savitzky-Golay Filter

### DSP / Noise Filter
1. Ehlers Super Smoother Filter
2. Ehlers Roofing Filter

### Oscillator / Momentum
1. Laguerre RSI
2. Ehlers Center of Gravity (CoG)
3. Ehlers Decycler Oscillator

### Cycle Detection
1. Ehlers Even Better Sinewave
2. Ehlers Cyber Cycle

### Predictive / Statistical
1. Kalman Filter (1D)
2. Least Squares Moving Average (LSMA)

### Adaptive / Volatility Trend
1. MESA Adaptive Moving Average (MAMA)
2. Fractal Adaptive Moving Average (FRAMA)
3. T3 Moving Average
4. Kaufman Adaptive Moving Average (KAMA)
5. McGinley Dynamic

### Moving Averages (Low Lag)
1. Zero Lag Exponential Moving Average (ZLEMA)
2. Hull Moving Average (HMA)

---

## 3. Comparison Tables

Please refer to the generated `low_latency_indicators.xlsx` and `low_latency_indicators.csv` files for the complete, detailed comparison tables containing all required evaluation criteria (Mathematical Principle, Buy/Sell Conditions, False Signal Rate, Compatibility, etc.).

---

## 4. Final Recommendations

When dealing with near-zero latency, you are always trading off between **Lag** and **Noise (False Signals)**.
- For **Trend Following**, the **Jurik Moving Average (JMA)** is universally considered the gold standard, offering unmatched smoothness with virtually zero lag. If JMA is too complex for implementation, **ALMA** or **Ehlers Super Smoother** are the best open-source alternatives.
- For **Oscillators/Reversals**, **Laguerre RSI** heavily outperforms traditional RSI and Stochastics by removing lag and reacting instantly to price shifts without the noise.
- For **Cycle Detection**, **Ehlers Even Better Sinewave** is revolutionary as it solves the problem of oscillators failing during trends by pinning its value at extremes when a trend is detected.
- For **Predictive Analytics**, the **Kalman Filter** provides institutional-grade state estimation, making it incredibly powerful for algorithmic HFT and statistical arbitrage.

---

## 5. Best Indicator Combinations for Strategy Development

To avoid multicollinearity (using indicators that measure the same thing), combinations must pair indicators from *different* categories.

### Combination 1: The Adaptive Trend & Cycle Combo
- **Trend Filter:** Ehlers Super Smoother Filter or ALMA (Slow period)
- **Oscillator/Cycle:** Laguerre RSI or Ehlers Even Better Sinewave (Fast period)
- **Why it works:** The slow filter determines the macro trend with zero noise. The fast Laguerre RSI pinpoints pullbacks and reversals within that trend with near-zero lag. This combination completely avoids lagging SMAs and standard RSIs.

### Combination 2: The Chaos & Volatility Breakout Combo
- **Trend/Volatility:** Fractal Adaptive Moving Average (FRAMA)
- **Momentum:** Ehlers Decycler Oscillator
- **Why it works:** FRAMA stays perfectly flat during consolidation (chaos) and ramps up only when a true volatility breakout occurs. The Decycler Oscillator confirms the momentum of the breakout with zero lag, unlike MACD.

### Combination 3: The Predictive State Combo
- **Estimator:** Kalman Filter
- **Noise Filter:** Jurik Moving Average (JMA)
- **Why it works:** The Kalman filter predicts the next price state. JMA provides a perfectly smooth baseline of current price. When price deviates significantly from the Kalman estimate while JMA confirms the direction, it yields a highly robust, purely statistical entry signal.

**Combinations to Avoid:**
- HMA + ZLEMA: Both are aggressive low-lag MAs that will overshoot simultaneously, doubling your false signals.
- ALMA + JMA: Both serve the exact same purpose (noise filtering with low lag). Use one or the other.

---

## 6. Complete Implementation Notes for Pine Script v6

### General Advice for Pine Script v6:
- Avoid loops (`for` or `while`) where array manipulation isn't strictly necessary. Pine Script is vectorized; recursive calculations using `var` and `[1]` historical referencing are much faster.
- Use `ta.` built-in functions wherever possible (`ta.alma`, `ta.hma`, `ta.linreg`) as they are optimized in C++ backend and execute faster than custom code.

### Specific Implementations:

#### Laguerre RSI
```pine
//@version=6
indicator("Laguerre RSI")
gamma = input.float(0.5, "Gamma")
var l0 = 0.0
var l1 = 0.0
var l2 = 0.0
var l3 = 0.0
l0 := (1 - gamma) * close + gamma * nz(l0[1])
l1 := -gamma * l0 + nz(l0[1]) + gamma * nz(l1[1])
l2 := -gamma * l1 + nz(l1[1]) + gamma * nz(l2[1])
l3 := -gamma * l2 + nz(l2[1]) + gamma * nz(l3[1])
cu = (l0 >= l1 ? l0 - l1 : 0) + (l1 >= l2 ? l1 - l2 : 0) + (l2 >= l3 ? l2 - l3 : 0)
cd = (l0 < l1 ? l1 - l0 : 0) + (l1 < l2 ? l2 - l1 : 0) + (l2 < l3 ? l3 - l2 : 0)
lrsi = cu + cd != 0 ? cu / (cu + cd) : 0
plot(lrsi, color=color.blue)
```

#### Ehlers Super Smoother Filter
```pine
//@version=6
indicator("Ehlers Super Smoother")
length = input.int(10, "Length")
var a1 = math.exp(-math.sqrt(2) * math.pi / length)
var b1 = 2 * a1 * math.cos(math.sqrt(2) * math.pi / length)
var c2 = b1
var c3 = -a1 * a1
var c1 = 1 - c2 - c3
var ss = 0.0
ss := c1 * (close + nz(close[1])) / 2 + c2 * nz(ss[1]) + c3 * nz(ss[2])
plot(ss, color=color.red)
```

#### Arnaud Legoux Moving Average (ALMA)
```pine
//@version=6
indicator("ALMA")
length = input.int(9, "Length")
offset = input.float(0.85, "Offset")
sigma = input.float(6.0, "Sigma")
alma_val = ta.alma(close, length, offset, sigma)
plot(alma_val, color=color.green)
```
"""

with open("research_report.md", "w") as f:
    f.write(report)

print("Report generated.")
