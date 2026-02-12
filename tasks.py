"""Task and goal planning domain logic."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Dict, List


MONEY_STEPS = [10000, 30000, 60000, 100000, 200000]


@dataclass
class TaskItem:
    title: str
    done: bool = False


@dataclass
class GoalPlan:
    goal: str
    path_name: str
    current_stage: str
    tasks: List[TaskItem]


def money_ladder() -> List[Dict[str, str]]:
    return [
        {
            "step": "10k",
            "requirements": "Базовый навык + 1 платный заказ/подработка.",
            "actions": "Портфолио, первый оффер, ежедневные отклики.",
            "skills": "Коммуникация, дисциплина, базовая экспертиза.",
            "risks": "Страх продаж, хаотичность, откладывание действий.",
        },
        {
            "step": "30k",
            "requirements": "2-3 стабильных клиента или регулярные смены.",
            "actions": "Стандартизировать услуги и отчетность.",
            "skills": "Планирование недели, приоритизация, переговоры.",
            "risks": "Недооценка ценника, выгорание от операционки.",
        },
        {
            "step": "60k",
            "requirements": "Стабильный поток лидов и повторные заказы.",
            "actions": "Поднять чек, сузить специализацию, кейсы.",
            "skills": "Упаковка кейсов, метрики, клиентский сервис.",
            "risks": "Зависимость от одного клиента, отсутствие резерва.",
        },
        {
            "step": "100k",
            "requirements": "Система продаж и операционная рутина.",
            "actions": "Внедрить воронку, автоматизацию и KPI.",
            "skills": "Процессы, финучет, управление проектами.",
            "risks": "Рост хаоса без регламентов, кассовые разрывы.",
        },
        {
            "step": "200k+",
            "requirements": "Масштабируемая модель и команда/партнеры.",
            "actions": "Делегирование, продуктовая линейка, бренд.",
            "skills": "Лидерство, стратегия, риск-менеджмент.",
            "risks": "Ошибки найма, потеря фокуса, перегруз.",
        },
    ]


def build_initial_plan(goal: str, path_name: str) -> GoalPlan:
    today = date.today().strftime("%d.%m.%Y")
    return GoalPlan(
        goal=goal,
        path_name=path_name,
        current_stage="Старт: диагностика и первые действия",
        tasks=[
            TaskItem(title=f"Сформулировать результат по цели '{goal}' на 30 дней"),
            TaskItem(title="Выделить 60-90 минут в календаре на ежедневную работу"),
            TaskItem(title="Сделать 1 практическое действие по выбранному пути"),
            TaskItem(title=f"Подвести итог дня и зафиксировать уроки ({today})"),
        ],
    )


def completion_rate(tasks: List[TaskItem]) -> float:
    if not tasks:
        return 0.0
    done = sum(1 for t in tasks if t.done)
    return (done / len(tasks)) * 100
