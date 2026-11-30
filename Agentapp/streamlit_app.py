import httpx
import streamlit as st

st.set_page_config(page_title="Agentic Shopping Assistant", page_icon="🛍️", layout="wide")
st.title("🛍️ Agentic AI Shopping Assistant")

query = st.text_area(
    "What are you looking for?",
    value="I need a black jean with price less than ₹2000 and good quality.",
    height=100,
)

if st.button("Find recommendations", type="primary"):
    if not query.strip():
        st.warning("Enter a shopping requirement.")
    else:
        result = None
        with st.spinner("Searching and comparing products..."):
            try:
                response = httpx.post(
                    "http://127.0.0.1:8001/recommend",
                    json={"query": query},
                    timeout=60,
                )
                result = response.json()
                st.session_state["execution_trace"] = result.get("execution_trace", [])
                if response.is_error:
                    st.error(result.get("detail", f"Request failed with HTTP {response.status_code}."))
                    result = None
            except httpx.HTTPError as exc:
                st.error(f"Could not reach the recommendation service: {exc}")
                st.session_state["execution_trace"] = []
            except ValueError as exc:
                st.error(f"The recommendation service returned invalid JSON: {exc}")
                st.session_state["execution_trace"] = []

        if result is not None:
            recommendations = result["recommended_products"]
            if not recommendations:
                st.subheader("Identified requirements")
                st.json(result["identified_requirements"])
                st.info(
                    "No in-stock products matched your request. "
                    "Try a broader search or relax your filters."
                )
            else:
                left, right = st.columns([1, 2])
                with left:
                    st.subheader("Identified requirements")
                    st.json(result["identified_requirements"])
                    st.metric("Confidence", f"{result['confidence_score']:.0%}")
                with right:
                    st.subheader("Comparison")
                    st.dataframe(result["comparison"], use_container_width=True)

                st.subheader("Recommendations")
                for recommendation in recommendations:
                    with st.expander(
                        f"{recommendation['name']} - {recommendation['score']:.1f}/100",
                        expanded=True,
                    ):
                        for reason in recommendation["reasoning"]:
                            st.write(f"- {reason}")

with st.expander("Execution console — LLM and tool calls", expanded=False):
    execution_trace = st.session_state.get("execution_trace", [])
    if not execution_trace:
        st.info("Run a search to see LLM and tool inputs, outputs, timings, and errors.")
    else:
        summary = [
            {
                "time": event["timestamp"],
                "type": event["kind"],
                "call": event["name"],
                "status": event["status"],
                "duration_ms": event["duration_ms"],
            }
            for event in execution_trace
        ]
        st.dataframe(summary, use_container_width=True, hide_index=True)
        selected_event = st.selectbox(
            "Call details",
            options=range(len(execution_trace)),
            format_func=lambda index: (
                f"{index + 1}. {execution_trace[index]['kind']} — "
                f"{execution_trace[index]['name']} ({execution_trace[index]['status']})"
            ),
        )
        st.json(execution_trace[selected_event])
