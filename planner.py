from typing import Dict, List, Tuple, Union
import datetime


def _bmr_mifflin_segor(weight_kg: float, height_cm: float, age: int, sex: str) -> float:
    """Calculate BMR using Mifflin-St Jeor equation."""
    if sex.lower() in ('male', 'm'):
        s = 5
    else:
        s = -161
    return 10 * weight_kg + 6.25 * height_cm - 5 * age + s


def _tdee(bmr: float, activity_level: str) -> float:
    activity_map = {'low': 1.2, 'moderate': 1.5, 'high': 1.75}
    return bmr * activity_map.get(activity_level, 1.5)


def _calorie_target(tdee: float, goal: str, intensity: str) -> Tuple[float, str]:
    """Return daily calorie target and a short description.

    goal: 'lose' | 'maintain' | 'gain'
    intensity: 'low' | 'moderate' | 'high' (how aggressive to be)
    """
    # base adjustments
    if goal == 'lose':
        base_deficit = 0.15
    elif goal == 'gain':
        base_deficit = -0.12
    else:
        base_deficit = 0.0

    # intensity modifier
    int_map = {'low': 0.5, 'moderate': 1.0, 'high': 1.5}
    mod = int_map.get(intensity, 1.0)

    adj = base_deficit * mod
    target = tdee * (1 - adj)
    descr = f"Goal: {goal}, intensity: {intensity} (adj {adj:.2%})"
    return target, descr


def _to_time(obj: Union[str, datetime.time]) -> datetime.time:
    if isinstance(obj, datetime.time):
        return obj
    if isinstance(obj, str):
        try:
            parts = obj.split(':')
            return datetime.time(int(parts[0]), int(parts[1]))
        except Exception:
            return datetime.time(6, 30)
    return datetime.time(6, 30)


def _add_minutes(t: datetime.time, minutes: int) -> datetime.time:
    dt = datetime.datetime.combine(datetime.date.today(), t)
    dt += datetime.timedelta(minutes=minutes)
    return dt.time()


def generate_30_day_plan(
    weight_kg: float,
    height_m: float,
    age: int,
    sex: str,
    activity_level: str,
    goal: str = 'maintain',
    intensity: str = 'moderate',
    profession: str = '',
    wake_time: Union[str, datetime.time] = '06:30',
    work_end_time: Union[str, datetime.time] = '18:00',
    steps_goal: int = 8000,
) -> Dict[str, List[str]]:
    """Generate a 30-day plan with a timed daily timetable.

    Additional params:
    - profession: free text (for display only)
    - wake_time, work_end_time: string 'HH:MM' or datetime.time
    - steps_goal: desired daily steps
    """
    height_cm = height_m * 100
    bmr = _bmr_mifflin_segor(weight_kg, height_cm, age, sex)
    tdee = _tdee(bmr, activity_level)
    calorie_target, descr = _calorie_target(tdee, goal, intensity)

    wake = _to_time(wake_time)
    work_end = _to_time(work_end_time)

    # Decide workout timing: after work_end + 30 minutes
    workout_start = _add_minutes(work_end, 30)

    # Workout duration based on intensity
    dur_map = {'low': 25, 'moderate': 40, 'high': 50}
    workout_dur = dur_map.get(intensity, 40)
    workout_end = _add_minutes(workout_start, workout_dur)

    # Steps distribution: majority after work
    post_work_steps = int(steps_goal * 0.6)
    incidental_steps = steps_goal - post_work_steps

    plan: Dict[str, List[str]] = {}
    for day in range(1, 31):
        items: List[str] = []
        # header info
        items.append(f'Calorie target: {int(calorie_target)} kcal/day — {descr}')
        if profession:
            items.append(f'Profession: {profession}')
        items.append(f'Wake up: {wake.strftime("%H:%M")}')

        # Meal times (simple rules)
        breakfast_time = _add_minutes(wake, 30)
        lunch_time = datetime.time(13, 0)
        dinner_time = _add_minutes(work_end, 60)

        # Meals (content depends on goal)
        if goal == 'gain':
            items.append(f'Breakfast ({breakfast_time.strftime("%H:%M")}): Oatmeal with whole milk, banana, peanut butter')
            items.append(f'Lunch ({lunch_time.strftime("%H:%M")}): Chicken rice bowl with extra oil and avocado')
            items.append(f'Dinner ({dinner_time.strftime("%H:%M")}): Salmon, sweet potato, salad with nuts')
            items.append('Snack: Greek yogurt with honey and nuts')
        elif goal == 'lose':
            items.append(f'Breakfast ({breakfast_time.strftime("%H:%M")}): Greek yogurt, berries, chia (protein-forward)')
            items.append(f'Lunch ({lunch_time.strftime("%H:%M")}): Grilled chicken salad with a small portion of quinoa')
            items.append(f'Dinner ({dinner_time.strftime("%H:%M")}): Steamed fish, lots of mixed vegetables')
            items.append('Snack: Apple or raw veggies (light)')
        else:
            items.append(f'Breakfast ({breakfast_time.strftime("%H:%M")}): Eggs and toast with fruit (balanced)')
            items.append(f'Lunch ({lunch_time.strftime("%H:%M")}): Turkey/veg bowl with rice or potato')
            items.append(f'Dinner ({dinner_time.strftime("%H:%M")}): Stir-fry with tofu or lean protein and rice')
            items.append('Snack: Mixed nuts or yogurt (moderate)')

        # Work schedule
        items.append(f'Work until: {work_end.strftime("%H:%M")}')

        # Workout schedule after work
        if day % 7 == 0:
            workout_text = f'Rest: light stretching or walk (20-30 min)'
        else:
            if intensity == 'low':
                workout_text = f'Workout ({workout_start.strftime("%H:%M")} - {workout_end.strftime("%H:%M")}): Light cardio and mobility ({workout_dur} min)'
            elif intensity == 'high':
                workout_text = f'Workout ({workout_start.strftime("%H:%M")} - {workout_end.strftime("%H:%M")}): Intense HIIT/Strength ({workout_dur} min)'
            else:
                workout_text = f'Workout ({workout_start.strftime("%H:%M")} - {workout_end.strftime("%H:%M")}): Moderate strength/cardio ({workout_dur} min)'
        items.append(workout_text)

        # Steps guidance
        items.append(f'Steps goal: {steps_goal} steps/day — suggested post-work walk: {post_work_steps} steps; incidental: {incidental_steps} steps')

        plan[f'Day {day}'] = items

    plan['Summary'] = [
        f'BMR: {int(bmr)} kcal/day',
        f'TDEE: {int(tdee)} kcal/day',
        f'Calorie target: {int(calorie_target)} kcal/day',
        descr,
        f'Wake: {wake.strftime("%H:%M")}',
        f'Work end: {work_end.strftime("%H:%M")}',
        f'Steps goal: {steps_goal}',
    ]
    return plan
