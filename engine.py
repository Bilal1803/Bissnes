"""Core session engine and business logic composition."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any, Dict, List

import streamlit as st

from coach import PersonalCoach
from education import get_track, list_tracks
from llm import LLMClient
from tasks import GoalPlan, TaskItem, build_initial_plan, completion_rate, money_ladder


class AppEngine:
    def __init__(self) -> None:
        self.llm_client = LLMClient()
        self.coach = PersonalCoach(self.llm_client)
        self._ensure_state()

    def _ensure_state(self) -> None:
        defaults: Dict[str, Any] = {
            "profile": {},
            "goal_plan": None,
            "decision_history": [],
            "coach_memory": {
                "goal": "",
                "path": "",
                "progress_notes": [],
            },
            "stories": [
                {
                    "title": "Кейс: от 0 до первых 30k",
                    "content": "Пользователь выбрал лидогенерацию, сделал 3 теста и нашел рабочий оффер за 21 день.",
                },
                {
                    "title": "Поддержка недели",
                    "content": "Небольшой шаг каждый день лучше, чем идеальный план без действий.",
                },
            ],
        }
        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value

    def save_profile(self, profile_data: Dict[str, str]) -> None:
        st.session_state.profile = profile_data

    def discover_for_user(self, answers: Dict[str, str]) -> str:
        recommendation = self.coach.discover_path(answers)
        self._add_decision("no_idea_discovery", answers, recommendation)
        return recommendation

    def analyze_idea(self, idea: str, context: Dict[str, str]) -> str:
        analysis = self.coach.analyze_existing_idea(idea, context)
        self._add_decision("idea_analysis", {"idea": idea, **context}, analysis)
        return analysis

    def create_plan(self, goal: str, path_name: str) -> GoalPlan:
        plan = build_initial_plan(goal, path_name)
        st.session_state.goal_plan = asdict(plan)
        st.session_state.coach_memory["goal"] = goal
        st.session_state.coach_memory["path"] = path_name
        return plan

    def get_plan(self) -> GoalPlan | None:
        raw = st.session_state.goal_plan
        if not raw:
            return None
        tasks = [TaskItem(**t) for t in raw["tasks"]]
        return GoalPlan(
            goal=raw["goal"],
            path_name=raw["path_name"],
            current_stage=raw["current_stage"],
            tasks=tasks,
        )

    def update_task(self, index: int, done: bool) -> None:
        plan = self.get_plan()
        if not plan or index >= len(plan.tasks):
            return
        plan.tasks[index].done = done
        st.session_state.goal_plan = {
            "goal": plan.goal,
            "path_name": plan.path_name,
            "current_stage": plan.current_stage,
            "tasks": [asdict(t) for t in plan.tasks],
        }

    def review_daily_progress(self, blockers: str) -> str:
        plan = self.get_plan()
        if not plan:
            return "Сначала сформируйте цель и план, чтобы коуч мог дать персональную обратную связь."
        done_tasks = [t.title for t in plan.tasks if t.done]
        review = self.coach.review_day(plan.goal, done_tasks, blockers)
        st.session_state.coach_memory["progress_notes"].append(review)
        return review

    def list_education(self):
        return list_tracks()

    def get_education_track(self, slug: str):
        return get_track(slug)

    def get_money_ladder(self) -> List[Dict[str, str]]:
        return money_ladder()

    def plan_completion(self) -> float:
        plan = self.get_plan()
        return completion_rate(plan.tasks) if plan else 0.0

    def _add_decision(self, kind: str, payload: Dict[str, str], output: str) -> None:
        st.session_state.decision_history.append(
            {
                "kind": kind,
                "payload": payload,
                "result": output,
            }
        )
