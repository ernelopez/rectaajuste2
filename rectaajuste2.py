import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

def ecuacion_recta(m, h):
    if h >= 0:
        return rf"y={m:.3f}x+{h:.3f}"
    else:
        return rf"y={m:.3f}x-{abs(h):.3f}"

st.set_page_config(page_title="Ajuste lineal", layout="centered")

# ---------------------------------------------------
# Estado de la aplicación
# ---------------------------------------------------

if "mostrar" not in st.session_state:
    st.session_state.mostrar = False

if "ajuste" not in st.session_state:
    st.session_state.ajuste = False


# ---------------------------------------------------
# Funciones
# ---------------------------------------------------

def parsear(texto):
    xs = []
    ys = []

    for linea in texto.split("\n"):
        linea = linea.strip()

        if linea == "":
            continue

        try:
            a, b = linea.split(",")
            xs.append(float(a))
            ys.append(float(b))
        except:
            return None, None

    return np.array(xs), np.array(ys)


def suma_cuadrados(x, y, m, h):
    return np.sum((y - (m * x + h)) ** 2)


def dibujar(x, y, pendiente, ordenada, mostrar_ajuste=False):

    fig, ax = plt.subplots(figsize=(7,5))

    ax.scatter(x, y, color="black", s=50, zorder=5)

    xmin = 0
    xmax = max(x) * 1.1

    xx = np.linspace(xmin, xmax, 200)

    # -------------------------
    # Recta del alumno
    # -------------------------

    yy = pendiente * xx + ordenada

    ax.plot(
        xx,
        yy,
        color="tab:blue",
        linewidth=2,
        label="Tu recta"
    )

    y_pred = pendiente * x + ordenada

    for xi, yi, yp in zip(x, y, y_pred):
        ax.plot([xi, xi], [yi, yp], color="red")

    # -------------------------
    # Ajuste óptimo
    # -------------------------

    if mostrar_ajuste:

        a, b = np.polyfit(x, y, 1)

        yy2 = a * xx + b

        ax.plot(
            xx,
            yy2,
            color="green",
            linewidth=3,
            label="Mínimos cuadrados"
        )

    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)

    ax.set_xlabel("x")
    ax.set_ylabel("y")

    ax.grid(True, alpha=0.3)

    ax.legend()

    return fig


# ---------------------------------------------------
# Interfaz
# ---------------------------------------------------

st.title("Ajuste lineal por cuadrados mínimos")

st.write(
    "Ingresá una pareja x,y por línea."
)

default = """1.1,2.3
1.9,3.8
2.5,7.1
3.0,5.9"""

texto = st.text_area(
    "Datos",
    value=default,
    height=170
)

# ---------------------------------------------------
# Botón Mostrar gráfico
# ---------------------------------------------------

if st.button("Mostrar gráfico"):

    x, y = parsear(texto)

    if x is None or len(x) < 2:

        st.warning("Los datos son inválidos.")

    else:

        st.session_state.x = x
        st.session_state.y = y

        st.session_state.pendiente = 0.0
        st.session_state.ordenada = float(np.mean(y))

        st.session_state.mostrar = True
        st.session_state.ajuste = False


# ---------------------------------------------------
# Segunda etapa
# ---------------------------------------------------

if st.session_state.mostrar:

    x = st.session_state.x
    y = st.session_state.y

    st.subheader("Probá tu propia recta")

    col1, col2 = st.columns(2)

    with col1:

        pendiente = st.number_input(
            "Pendiente",
            value=float(st.session_state.pendiente),
            step=0.1,
            format="%.3f"
        )

    with col2:

        ordenada = st.number_input(
            "Ordenada al origen",
            value=float(st.session_state.ordenada),
            step=0.1,
            format="%.3f"
        )

    st.session_state.pendiente = pendiente
    st.session_state.ordenada = ordenada

    ss_usuario = suma_cuadrados(
        x,
        y,
        pendiente,
        ordenada
    )

    fig = dibujar(
        x,
        y,
        pendiente,
        ordenada,
        mostrar_ajuste=st.session_state.ajuste
    )

    st.pyplot(fig)

    st.metric(
        "Suma de cuadrados (tu recta)",
        f"{ss_usuario:.4f}"
    )

    if st.button("Ajuste"):

        st.session_state.ajuste = True
        st.rerun()

# ---------------------------------------------------
# Resultados
# ---------------------------------------------------

if st.session_state.mostrar and st.session_state.ajuste:

    x = st.session_state.x
    y = st.session_state.y

    a, b = np.polyfit(x, y, 1)

    ss = suma_cuadrados(x, y, a, b)

    st.divider()

    st.subheader("Resultado")

    col1, col2 = st.columns(2)

    with col1:

        st.write("### Tu recta")

        st.latex(
            rf"y={st.session_state.pendiente:.3f}x+{st.session_state.ordenada:.3f}"
        )

        st.write(
            f"Suma de cuadrados: **{suma_cuadrados(x,y,st.session_state.pendiente,st.session_state.ordenada):.4f}**"
        )

    with col2:

        st.write("### Mínimos cuadrados")

        st.latex(ecuacion_recta(st.session_state.pendiente,
                        st.session_state.ordenada))

        st.write(
            f"Suma de cuadrados: **{ss:.4f}**"
        )
