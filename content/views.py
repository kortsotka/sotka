from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import VideoContent, PhotoContent, NutritionArticle, Recipe, SportsNutrition


@login_required
def video_list(request):
    muscle_group = request.GET.get('muscle_group', '')
    if muscle_group:
        videos = VideoContent.objects.filter(muscle_group=muscle_group)
    else:
        videos = VideoContent.objects.all()
    
    return render(request, 'content/video_list.html', {
        'videos': videos,
        'current_group': muscle_group,
        'muscle_groups': VideoContent.MUSCLE_GROUP_CHOICES,
    })


@login_required
def photo_list(request):
    muscle_group = request.GET.get('muscle', '')
    
    if muscle_group:
        photos = PhotoContent.objects.filter(muscle_group=muscle_group).prefetch_related('exercise_photos').order_by('-created_at')
    else:
        photos = PhotoContent.objects.all().prefetch_related('exercise_photos').order_by('-created_at')
    
    return render(request, 'content/photo_list.html', {
        'photos': photos,
        'current_group': muscle_group,
    })


@login_required
def nutrition_view(request):
    """Основная страница питания с AI-калькулятором, рецептами и спортпитом"""
    
    # AI расчет
    result = None
    user_data = None
    
    if request.method == 'POST' and request.POST.get('calculate') == '1':
        gender = request.POST.get('gender', 'male')
        age = request.POST.get('age', '25')
        weight = request.POST.get('weight', '70')
        height = request.POST.get('height', '170')
        goal = request.POST.get('goal', 'lose')
        activity = request.POST.get('activity', 'moderate')
        meals = request.POST.get('meals', '4')
        
        try:
            weight = float(weight)
            height = float(height)
            age = int(age)
            meals = int(meals)
        except (ValueError, TypeError):
            weight = 70
            height = 170
            age = 25
            meals = 4
        
        user_data = {
            'gender': gender, 'age': age, 'weight': weight,
            'height': height, 'goal': goal, 'activity': activity, 'meals': meals,
        }
        
        # Расчет BMR по формуле Миффлина-Сан Жеора
        if gender == 'male':
            bmr = 10 * weight + 6.25 * height - 5 * age + 5
        else:
            bmr = 10 * weight + 6.25 * height - 5 * age - 161
        
        # Коэффициент активности
        activity_factors = {
            'sedentary': 1.2, 'light': 1.375, 'moderate': 1.55,
            'active': 1.725, 'very_active': 1.9,
        }
        factor = activity_factors.get(activity, 1.55)
        
        # TDEE
        tdee = bmr * factor
        
        # Целевые калории
        if goal == 'lose':
            target_calories = tdee - 500
            goal_text = 'Похудение'
        elif goal == 'gain':
            target_calories = tdee + 400
            goal_text = 'Набор мышечной массы'
        else:
            target_calories = tdee
            goal_text = 'Поддержание веса'
        
        # БЖУ
        if goal == 'gain':
            protein_kg = 2.2
            fat_percent = 0.25
        elif goal == 'lose':
            protein_kg = 2.0
            fat_percent = 0.20
        else:
            protein_kg = 1.8
            fat_percent = 0.25
        
        protein_g = round(weight * protein_kg)
        protein_cal = protein_g * 4
        
        fat_cal = target_calories * fat_percent
        fat_g = round(fat_cal / 9)
        
        carbs_cal = target_calories - protein_cal - fat_cal
        carbs_g = max(round(carbs_cal / 4), 50)
        
        # По приемам пищи
        cal_per_meal = round(target_calories / meals)
        prot_per_meal = round(protein_g / meals)
        carbs_per_meal = round(carbs_g / meals)
        fat_per_meal = round(fat_g / meals)
        
        # Рекомендации по продуктам
        protein_foods = [
            'Куриная грудка (100г = 31г белка, 165 ккал)',
            'Яичные белки (4 шт = 14г белка, 68 ккал)',
            'Творог 5% (150г = 27г белка, 180 ккал)',
            'Белая рыба (150г = 30г белка, 150 ккал)',
            'Говядина постная (100г = 26г белка, 170 ккал)',
            'Греческий йогурт (200г = 20г белка, 120 ккал)',
            'Протеин сывороточный (30г = 24г белка, 120 ккал)',
            'Индейка (100г = 29г белка, 135 ккал)',
        ]
        
        carbs_foods = [
            'Рис бурый (100г вар. = 23г угл, 110 ккал)',
            'Гречка (100г вар. = 25г угл, 130 ккал)',
            'Овсянка (50г сух. = 30г угл, 175 ккал)',
            'Макароны тв. сортов (100г = 25г угл, 130 ккал)',
            'Картофель печеный (200г = 34г угл, 160 ккал)',
            'Батат (150г = 30г угл, 135 ккал)',
            'Хлеб цельнозерновой (2 куска = 30г угл, 160 ккал)',
            'Киноа (100г вар. = 21г угл, 120 ккал)',
        ]
        
        fat_foods = [
            'Авокадо (1/2 шт = 15г жиров, 160 ккал)',
            'Орехи миндаль (30г = 15г жиров, 180 ккал)',
            'Оливковое масло (1 ст.л = 14г жиров, 120 ккал)',
            'Лосось (100г = 13г жиров, 208 ккал)',
            'Семена чиа (1 ст.л = 4г жиров, 60 ккал)',
            'Яичные желтки (2 шт = 10г жиров, 110 ккал)',
        ]
        
        # Генерируем примерное меню
        import random
        meal_names = ['Завтрак', 'Второй завтрак', 'Обед', 'Полдник', 'Ужин', 'Легкий перекус']
        menu = []
        
        for i in range(meals):
            menu.append({
                'name': meal_names[i] if i < len(meal_names) else f'Прием {i+1}',
                'protein': random.choice(protein_foods),
                'carbs': random.choice(carbs_foods),
                'fat': random.choice(fat_foods),
                'calories': cal_per_meal,
            })
        
        # Рекомендации
        if goal == 'lose':
            recommendations = [
                '🔥 Создайте дефицит 500 ккал в день для похудения на 0.5 кг в неделю',
                '🏃 Кардио 3-4 раза в неделю по 30-45 минут',
                '🥗 Увеличьте потребление овощей и клетчатки',
                '💧 Пейте 2-3 литра воды в день',
                '🚫 Исключите сахар, мучное, фастфуд',
                '🍽️ Последний прием пищи за 3 часа до сна',
            ]
        elif goal == 'gain':
            recommendations = [
                '💪 Профицит 400 ккал для роста мышц',
                '🏋️ Силовые тренировки 4-5 раз в неделю',
                '🍚 Увеличьте потребление сложных углеводов',
                '🥩 Белок 2.2г на кг веса для роста мышц',
                '😴 Сон 8+ часов для восстановления',
                '📈 Увеличивайте веса постепенно',
            ]
        else:
            recommendations = [
                '⚖️ Поддерживайте текущий вес',
                '🏋️ Тренировки 3-4 раза в неделю',
                '🥗 Сбалансированное питание',
                '💧 Пейте достаточно воды',
                '😴 Сон 7-8 часов',
            ]
        
        result = {
            'bmr': round(bmr),
            'tdee': round(tdee),
            'target_calories': round(target_calories),
            'goal_text': goal_text,
            'protein': protein_g,
            'fat': fat_g,
            'carbs': carbs_g,
            'cal_per_meal': cal_per_meal,
            'prot_per_meal': prot_per_meal,
            'carbs_per_meal': carbs_per_meal,
            'fat_per_meal': fat_per_meal,
            'menu': menu,
            'recommendations': recommendations,
            'water': round(weight * 0.033, 1),
        }
    
    # Рецепты
    recipe_goal = request.GET.get('recipe_goal', '')
    recipe_meal = request.GET.get('recipe_meal', '')
    
    recipes = Recipe.objects.filter(is_approved=True)
    if recipe_goal and recipe_goal != 'all':
        recipes = recipes.filter(Q(goal=recipe_goal) | Q(goal='all'))
    if recipe_meal:
        recipes = recipes.filter(meal_type=recipe_meal)
    
    # Спортивное питание
    sport_category = request.GET.get('sport_category', '')
    sports_nutrition = SportsNutrition.objects.filter(is_approved=True)
    if sport_category:
        sports_nutrition = sports_nutrition.filter(category=sport_category)
    
    # Статьи
    articles = NutritionArticle.objects.all()
    
    context = {
        'articles': articles,
        'result': result,
        'user_data': user_data,
        'recipes': recipes,
        'recipe_goal': recipe_goal,
        'recipe_meal': recipe_meal,
        'recipe_goals': Recipe.GOAL_CHOICES,
        'recipe_meals': Recipe.MEAL_TYPE_CHOICES,
        'sports_nutrition': sports_nutrition,
        'sport_category': sport_category,
        'sport_categories': SportsNutrition.CATEGORY_CHOICES,
    }
    
    return render(request, 'content/nutrition.html', context)