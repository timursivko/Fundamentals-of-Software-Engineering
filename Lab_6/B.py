import xml.etree.ElementTree as ET
from datetime import date
from enum import StrEnum

import matplotlib.pyplot as plt


class FitnessLevel(StrEnum):
    BEGINNER = "начальный"
    INTERMEDIATE = "средний"
    ADVANCED = "продвинутый"


class WorkoutType(StrEnum):
    RUN="бег"
    WALK="ходьба"
    CYCLING="велосипед"
    SWIM="плавание"
    WORKOUT="силовая тренировка"

class Intensity(StrEnum):
    LOW = "низкая"
    MEDIUM = "средняя"
    HIGH = "высокая"

def get_stats(users, workouts):
    return {
        "total_workouts": len(workouts),
        "total_users": len(users),
        "total_calories": sum([i["calories"] for i in workouts]),
        "total_time": sum([i["duration"] for i in workouts]),
        "total_distance": sum([i["distance"] for i in workouts])
    }


def load_users_data():
    try:
        users_tree = ET.parse('users.xml')
        users = []
        for user_elem in users_tree.getroot().findall('user'):
            user = {
            'user_id': int(user_elem.find('user_id').text),
            'name': user_elem.find('name').text,
            'age': int(user_elem.find('age').text),
            'weight': int(user_elem.find('weight').text),
            'fitness_level': FitnessLevel(user_elem.find('fitness_level').text),
            'workouts': []
            }
            users.append(user)
        return users
    except FileNotFoundError:
        print("Файл не найден")
        return []

def load_workouts_data():
    try:
        work_tree = ET.parse('workouts.xml')
        workouts = []
        for work_elem in work_tree.getroot().findall('workout'):
            user = {
                'workout_id': int(work_elem.find('workout_id').text),
                'user_id': int(work_elem.find('user_id').text),
                'date': date.fromisoformat(work_elem.find('date').text),
                'type': WorkoutType(work_elem.find('type').text),
                'duration': int(work_elem.find('duration').text),
                'distance': int(work_elem.find('distance').text),
                'calories': int(work_elem.find('calories').text),
                'avg_heart_rate': int(work_elem.find('avg_heart_rate').text),
                'intensity': Intensity(work_elem.find('intensity').text)
            }
            workouts.append(user)
        return workouts
    except FileNotFoundError:
        print("Файл не найден")
        return []


def main():
    workouts = load_workouts_data()
    users = load_users_data()




if __name__ == '__main__':
    main()
