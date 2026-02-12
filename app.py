"""Entry point for the producer platform Streamlit app."""

from __future__ import annotations

from dotenv import load_dotenv
import streamlit as st

from engine import AppEngine
from ui import apply_ios_style, telegram_button


load_dotenv()
apply_ios_style()
engine = AppEngine()

st.title("🚀 Producer Platform")
st.caption("Персональный AI-коуч и навигатор пути в онлайн-бизнесе, удалённом заработке и предпринимательстве")

if engine.llm_client.available:
    st.success("AI-модуль подключён")
else:
    st.warning("AI-модуль работает в fallback-режиме: ответы и планы будут локальными, но полезными.")

pages = [
    "Мой путь",
    "Диагностика идеи",
    "Подбор пути",
    "Обучение",
    "Задачи и прогресс",
    "Лестница денег",
    "История решений",
    "Stories",
    "Админ",
]
page = st.sidebar.radio("Раздел", pages)
telegram_button()

if page == "Мой путь":
    st.subheader("🧭 Мой путь")
    plan = engine.get_plan()
    if plan:
        st.markdown(f"**Текущая цель:** {plan.goal}")
        st.markdown(f"**Выбранный способ заработка:** {plan.path_name}")
        st.markdown(f"**Текущий этап:** {plan.current_stage}")
        active = [t.title for t in plan.tasks if not t.done]
        st.markdown("**Активные задачи:**")
        for item in active or ["Нет активных задач"]:
            st.write(f"• {item}")
        next_step = active[0] if active else "Перейти на новый этап с коучем"
        st.info(f"Следующий шаг: {next_step}")
    else:
        st.info("Пока нет персонального плана. Создайте его в разделах 'Диагностика идеи' или 'Подбор пути'.")

elif page == "Диагностика идеи":
    st.subheader("Сценарий 1: у меня уже есть идея")
    idea = st.text_area("Опишите идею / текущий бизнес / план", height=120)
    goal = st.text_input("Цель на ближайшие 30-90 дней")
    context = st.text_area("Контекст: опыт, ресурсы, ограничения", height=100)

    if st.button("Сделать полный разбор", use_container_width=True):
        if not idea.strip():
            st.error("Добавьте описание идеи.")
        else:
            result = engine.analyze_idea(idea, {"goal": goal, "context": context})
            st.markdown("### Разбор коуча")
            st.write(result)
            path = st.text_input("Подтвердите выбранный путь после разбора", value="Развитие текущей идеи")
            if st.button("Создать персональный план"):
                engine.create_plan(goal or "Дойти до первых денег", path)
                st.success("План создан. Перейдите в раздел 'Мой путь'.")

elif page == "Подбор пути":
    st.subheader("Сценарий 2: нет идей и опыта")
    with st.form("discovery_form"):
        answers = {
            "experience": st.text_input("Опыт"),
            "skills": st.text_input("Навыки"),
            "interests": st.text_input("Интересы"),
            "income_goal": st.text_input("Цель по доходу"),
            "time": st.text_input("Доступное время в неделю"),
            "risk_level": st.selectbox("Уровень риска", ["Низкий", "Средний", "Высокий"]),
        }
        submitted = st.form_submit_button("Подобрать идеальный путь")

    if submitted:
        recommendation = engine.discover_for_user(answers)
        st.markdown("### Рекомендация коуча")
        st.write(recommendation)

    st.divider()
    goal = st.text_input("Цель, которую ставим в план", key="goal_discovery")
    path_name = st.text_input("Выбранный путь", key="path_discovery")
    if st.button("Создать план по выбранному пути", use_container_width=True):
        if not goal or not path_name:
            st.error("Заполните цель и путь.")
        else:
            engine.create_plan(goal, path_name)
            st.success("Готово! План создан.")

elif page == "Обучение":
    st.subheader("🎓 Обучение профессиям")
    tracks = engine.list_education()
    options = {track.title: track.slug for track in tracks}
    selected_title = st.selectbox("Выберите направление", list(options.keys()))
    track = engine.get_education_track(options[selected_title])

    st.markdown(f"### {track.title}")
    st.write(track.description)
    st.markdown(f"**Кому подходит:** {track.fit_for}")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Что нужно уметь**")
        for item in track.required_skills:
            st.write(f"• {item}")
        st.markdown("**План обучения**")
        for step in track.learning_plan:
            st.write(f"• {step}")
    with c2:
        st.markdown("**Стартовые задачи**")
        for item in track.starter_tasks:
            st.write(f"• {item}")
        st.markdown("**Путь к первым деньгам**")
        for step in track.first_money_path:
            st.write(f"• {step}")

elif page == "Задачи и прогресс":
    st.subheader("📋 Цели, задачи, прогресс")
    plan = engine.get_plan()
    if not plan:
        st.info("Сначала создайте персональный план.")
    else:
        st.write(f"**Цель:** {plan.goal}")
        st.write(f"**Путь:** {plan.path_name}")
        for i, task in enumerate(plan.tasks):
            checked = st.checkbox(task.title, value=task.done, key=f"task_{i}")
            if checked != task.done:
                engine.update_task(i, checked)

        progress = engine.plan_completion()
        st.progress(int(progress))
        st.caption(f"Выполнение плана: {progress:.1f}%")

        blockers = st.text_area("Что мешало сегодня?")
        if st.button("Получить обратную связь коуча", use_container_width=True):
            st.write(engine.review_daily_progress(blockers))

elif page == "Лестница денег":
    st.subheader("🪜 Лестница дохода")
    for row in engine.get_money_ladder():
        with st.container(border=True):
            st.markdown(f"### {row['step']}")
            st.write(f"**Требования:** {row['requirements']}")
            st.write(f"**Действия:** {row['actions']}")
            st.write(f"**Навыки:** {row['skills']}")
            st.write(f"**Риски:** {row['risks']}")

elif page == "История решений":
    st.subheader("🧠 История решений")
    history = st.session_state.decision_history
    if not history:
        st.info("История пока пуста.")
    else:
        for i, item in enumerate(reversed(history), start=1):
            with st.expander(f"Решение #{i}: {item['kind']}"):
                st.json(item["payload"])
                st.write(item["result"])

elif page == "Stories":
    st.subheader("📢 Stories")
    for story in st.session_state.stories:
        with st.container(border=True):
            st.markdown(f"### {story['title']}")
            st.write(story["content"])

elif page == "Админ":
    st.subheader("🔐 Админ-панель")
    st.caption("Публикация stories доступна только по секрету администратора.")
    secret = st.text_input("Admin secret", type="password")
    if secret:
        expected = st.secrets.get("ADMIN_SECRET", None)
        if expected is None:
            import os

            expected = os.getenv("ADMIN_SECRET", "")

        if secret == expected and expected:
            st.success("Доступ разрешен")
            with st.form("new_story"):
                title = st.text_input("Заголовок")
                content = st.text_area("Контент")
                ok = st.form_submit_button("Опубликовать")
            if ok and title and content:
                st.session_state.stories.insert(0, {"title": title, "content": content})
                st.success("Story опубликована")
        else:
            st.error("Неверный секрет.")
