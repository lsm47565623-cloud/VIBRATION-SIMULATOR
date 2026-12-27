import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="완충재의 진동 전달 시뮬레이터", layout="wide")

st.title("완충재의 진동 전달 시뮬레이터")
st.write(
    "전자부품을 완충재 위에 올려놓았을 때, 바닥에서 발생한 진동이 "
    "전자부품에 얼마나 전달되는지 단순화한 물리 모델로 살펴봅니다."
)

st.info(
    "이 프로그램은 실제 실리콘·EVA폼·코르크의 성능을 측정하는 실험이 아니라, "
    "질량-스프링-감쇠 모델에서 강성·감쇠비·진동 주파수가 진동 전달에 미치는 영향을 "
    "살펴보는 시뮬레이터입니다."
)

st.sidebar.header("시뮬레이션 조건")
mass = st.sidebar.slider("전자부품 질량 (kg)", 0.05, 2.00, 0.50, 0.05)
stiffness = st.sidebar.slider("완충재의 강성 k (N/m)", 100, 5000, 1200, 50)
damping_ratio = st.sidebar.slider("감쇠비 ζ", 0.00, 0.80, 0.20, 0.01)
input_frequency = st.sidebar.slider("바닥 진동 주파수 (Hz)", 0.1, 20.0, 3.0, 0.1)
input_acceleration = st.sidebar.slider("입력 진동 가속도 진폭 (m/s²)", 0.1, 10.0, 2.0, 0.1)

natural_frequency = (1 / (2 * np.pi)) * np.sqrt(stiffness / mass)
frequency_ratio = input_frequency / natural_frequency

denominator = (1 - frequency_ratio**2)**2 + (2 * damping_ratio * frequency_ratio)**2
if denominator <= 1e-12:
    transmissibility = float("inf")
else:
    transmissibility = np.sqrt(
        (1 + (2 * damping_ratio * frequency_ratio)**2) / denominator
    )

output_acceleration = input_acceleration * transmissibility

st.subheader("현재 조건의 계산 결과")
c1, c2, c3 = st.columns(3)
c1.metric("고유진동수", f"{natural_frequency:.2f} Hz")
c2.metric("진동 전달률", f"{transmissibility:.3f}")
c3.metric("전달된 가속도 진폭", f"{output_acceleration:.2f} m/s²")

st.caption(
    "진동 전달률이 1보다 크면 입력보다 진동이 커져 전달되고, "
    "1보다 작으면 입력보다 작은 진동이 전달됩니다."
)

frequencies = np.linspace(0.1, 20.0, 400)
ratios = frequencies / natural_frequency
denominators = (1 - ratios**2)**2 + (2 * damping_ratio * ratios)**2
numerators = 1 + (2 * damping_ratio * ratios)**2
transmissibilities = np.sqrt(numerators / np.maximum(denominators, 1e-12))

fig = go.Figure()
fig.add_trace(
    go.Scatter(
        x=frequencies,
        y=transmissibilities,
        mode="lines",
        name="진동 전달률",
    )
)
fig.add_vline(
    x=natural_frequency,
    line_dash="dash",
    annotation_text=f"고유진동수 {natural_frequency:.2f} Hz",
)
fig.add_vline(
    x=input_frequency,
    line_dash="dot",
    annotation_text=f"현재 입력 {input_frequency:.1f} Hz",
)
fig.add_hline(y=1, line_dash="dash", annotation_text="전달률 1")
fig.update_layout(
    title="바닥 진동 주파수에 따른 진동 전달률",
    xaxis_title="바닥 진동 주파수 (Hz)",
    yaxis_title="진동 전달률",
    template="plotly_white",
)
st.plotly_chart(fig, use_container_width=True)

st.subheader("입력과 전달된 가속도 비교")
comparison = pd.DataFrame(
    {
        "구분": ["바닥에서 입력된 진동", "전자부품에 전달된 진동"],
        "가속도 진폭 (m/s²)": [input_acceleration, output_acceleration],
    }
)
bar = go.Figure(
    data=[
        go.Bar(
            x=comparison["구분"],
            y=comparison["가속도 진폭 (m/s²)"],
            text=[f"{v:.2f}" for v in comparison["가속도 진폭 (m/s²)"]],
            textposition="outside",
        )
    ]
)
bar.update_layout(
    yaxis_title="가속도 진폭 (m/s²)",
    template="plotly_white",
    showlegend=False,
)
st.plotly_chart(bar, use_container_width=True)

st.subheader("결과 해석")
if frequency_ratio < 0.8:
    st.write(
        "현재 입력 주파수는 고유진동수보다 낮은 영역에 있습니다. "
        "이 조건에서는 계산된 전달률을 확인해 완충 구조의 진동 전달 정도를 해석할 수 있습니다."
    )
elif frequency_ratio <= 1.2:
    st.warning(
        "현재 입력 주파수가 고유진동수에 가까운 영역입니다. "
        "공진에 가까워지면 진동이 크게 증폭될 수 있으므로 전달률을 주의 깊게 살펴보세요."
    )
else:
    st.write(
        "현재 입력 주파수는 고유진동수보다 높은 영역에 있습니다. "
        "이 영역에서는 강성과 감쇠비에 따라 진동 전달률이 달라집니다."
    )

if transmissibility > 1:
    st.write("현재 조건에서는 진동 전달률이 1보다 커서 입력 진동보다 큰 진동이 전달되는 것으로 계산됩니다.")
else:
    st.write("현재 조건에서는 진동 전달률이 1 이하이므로 입력 진동보다 작거나 같은 진동이 전달되는 것으로 계산됩니다.")

with st.expander("사용한 물리 개념과 계산식 보기"):
    st.markdown(
        r"""
        - **훅의 법칙:** 완충재가 변형되면 원래 상태로 돌아가려는 탄성력이 생깁니다. \(F=-kx\)
        - **뉴턴 운동 제2법칙:** 물체에 작용하는 알짜힘은 질량과 가속도의 곱입니다. \(F=ma\)
        - **탄성 퍼텐셜 에너지:** 스프링처럼 탄성 변형된 물체에 저장되는 에너지입니다. \(E_p=\frac{1}{2}kx^2\)
        - **에너지 소산:** 완충재 내부의 마찰 등으로 진동 에너지 일부가 열 등으로 전환되는 현상입니다.
        - **고유진동수:** 질량과 강성에 의해 정해지는 계의 고유한 진동수입니다.

        고유진동수:
        \[
        f_n=\frac{1}{2\pi}\sqrt{\frac{k}{m}}
        \]

        주파수비 \(r=f/f_n\)일 때, 바닥 가진에 대한 절대 진동 전달률:
        \[
        T=\sqrt{\frac{1+(2\zeta r)^2}{(1-r^2)^2+(2\zeta r)^2}}
        \]

        전달된 가속도 진폭:
        \[
        a_{\mathrm{out}}=T a_{\mathrm{in}}
        \]
        """
    )

with st.expander("시뮬레이터의 가정과 한계"):
    st.write(
        "이 모델은 완충재를 선형 스프링과 점성 감쇠기로 단순화하고, "
        "바닥이 일정한 주파수와 진폭으로 진동한다고 가정합니다. "
        "실제 로봇 주행에서 나타나는 불규칙한 진동, 재료의 비선형 변형, "
        "접촉·미끄러짐, 완충재의 두께와 고정 상태 변화 등은 반영하지 않습니다. "
        "따라서 시뮬레이터 결과를 기존 로봇 실험의 RMS 가속도와 동일한 측정값으로 "
        "직접 비교하거나 실제 재료의 성능 순위로 해석해서는 안 됩니다."
    )

st.caption("탐구 주제: 완충재의 탄성과 에너지 소산에 따른 진동 전달 특성 분석")
