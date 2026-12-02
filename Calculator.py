import streamlit as st

st.set_page_config(
    page_title="Student Manager",
    layout="wide"
)

WEIGHTS = {
    "Final": 25,
    "Test": 20,
    "Quiz": 5,
    "Project": 20,
    "Classwork": 30
}

if "grades" not in st.session_state:
    st.session_state.grades = {
        "Final": [],
        "Test": [],
        "Quiz": [],
        "Project": []
    }

if "tasks" not in st.session_state:
    st.session_state.tasks = []

if "next_id" not in st.session_state:
    st.session_state.next_id = 0


def get_id():
    st.session_state.next_id += 1
    return st.session_state.next_id


def add_grade(category):
    st.session_state.grades[category].append(get_id())


def remove_grade(category, item_id):
    st.session_state.grades[category].remove(item_id)


def add_task():
    task = st.session_state.new_task.strip()

    if task:
        st.session_state.tasks.append({
            "id": get_id(),
            "name": task
        })

        st.session_state.new_task = ""


def remove_task(task_id):
    st.session_state.tasks = [
        task for task in st.session_state.tasks
        if task["id"] != task_id
    ]


st.title("Student Manager")

grade_tab, todo_tab = st.tabs([
    "Grade Manager",
    "To-Do List"
])


with grade_tab:

    st.header("Grade Manager")

    results = {}
    incomplete = False

    for category in st.session_state.grades:

        with st.expander(
            f"{category} ({WEIGHTS[category]}%)",
            expanded=True
        ):

            st.button(
                f"+ Add {category}",
                key=f"add_{category}",
                on_click=add_grade,
                args=(category,)
            )

            total_score = 0
            total_possible = 0

            if st.session_state.grades[category]:

                a, b, c, d, e = st.columns([3, 2, 2, 2, 1])

                a.write("Name")
                b.write("Score")
                c.write("Out of")
                d.write("Percentage")

            for item_id in st.session_state.grades[category]:

                a, b, c, d, e = st.columns([3, 2, 2, 2, 1])

                name = a.text_input(
                    "Name",
                    key=f"name_{item_id}",
                    label_visibility="collapsed",
                    placeholder=category
                )

                score = b.number_input(
                    "Score",
                    min_value=0.0,
                    value=None,
                    step=1.0,
                    key=f"score_{item_id}",
                    label_visibility="collapsed"
                )

                possible = c.number_input(
                    "Out of",
                    min_value=0.01,
                    value=None,
                    step=1.0,
                    key=f"possible_{item_id}",
                    label_visibility="collapsed"
                )

                if score is not None and possible is not None:

                    if score <= possible:

                        percentage = score / possible * 100

                        d.write(f"{percentage:.2f}%")

                        total_score += score
                        total_possible += possible

                    else:
                        d.write("Invalid")
                        incomplete = True

                else:
                    d.write("--")
                    incomplete = True

                e.button(
                    "-",
                    key=f"delete_{item_id}",
                    on_click=remove_grade,
                    args=(category, item_id)
                )

            if total_possible > 0:

                average = total_score / total_possible * 100

                results[category] = average

                st.write(
                    f"Category Grade: {average:.2f}%"
                )

            else:
                st.write("Category Grade: N/A")

    with st.expander("Classwork (30%)", expanded=True):

        classwork = st.number_input(
            "Classwork Percentage",
            min_value=0.0,
            max_value=100.0,
            value=None,
            step=1.0
        )

        if classwork is not None:
            results["Classwork"] = classwork

    weighted_total = 0
    completed_weight = 0

    st.divider()
    st.subheader("Grade Summary")

    a, b, c, d = st.columns([2, 1, 2, 2])

    a.write("Category")
    b.write("Weight")
    c.write("Grade")
    d.write("Contribution")

    for category, weight in WEIGHTS.items():

        a, b, c, d = st.columns([2, 1, 2, 2])

        a.write(category)
        b.write(f"{weight}%")

        if category in results:

            grade = results[category]
            contribution = grade * weight / 100

            weighted_total += contribution
            completed_weight += weight

            c.write(f"{grade:.2f}%")
            d.write(f"{contribution:.2f} / {weight}")

        else:
            c.write("N/A")
            d.write("--")

    st.divider()

    a, b, c = st.columns(3)

    if completed_weight > 0:

        current_grade = weighted_total / completed_weight * 100

        a.metric(
            "Current Grade",
            f"{current_grade:.2f}%"
        )

    else:
        a.metric("Current Grade", "N/A")

    b.metric(
        "Graded Weight",
        f"{completed_weight}%"
    )

    c.metric(
        "Weighted Points",
        f"{weighted_total:.2f} / 100"
    )

    if completed_weight == 100 and not incomplete:

        st.metric(
            "Final Grade",
            f"{weighted_total:.2f}%"
        )

    else:
        st.info("Final grade is not available until all grades are entered.")


with todo_tab:

    st.header("To-Do List")

    a, b = st.columns([9, 1])

    a.text_input(
        "New Task",
        key="new_task",
        placeholder="Enter a new task",
        label_visibility="collapsed"
    )

    b.button(
        "+",
        key="add_task",
        on_click=add_task
    )

    st.divider()

    completed = 0

    for task in st.session_state.tasks:

        task_id = task["id"]

        a, b = st.columns([9, 1])

        done = a.checkbox(
            task["name"],
            key=f"task_{task_id}"
        )

        if done:
            completed += 1

        b.button(
            "-",
            key=f"remove_task_{task_id}",
            on_click=remove_task,
            args=(task_id,)
        )

    total = len(st.session_state.tasks)

    st.divider()

    a, b, c = st.columns(3)

    a.metric("Total Tasks", total)
    b.metric("Completed", completed)
    c.metric("Remaining", total - completed)

    if total > 0:
        st.progress(completed / total)