# 中国宜居城市筛选工具
import requests
import json

# 获取天气数据（使用心知天气API，需要注册获取免费API Key）
def get_weather_data(city_name, api_key):
    url = f"https://api.seniverse.com/v3/weather/daily.json"
    params = {
        "key": api_key,
        "location": city_name,
        "language": "zh-Hans",
        "unit": "c",
        "start": 0,
        "days": 1
    }
    try:
        response = requests.get(url, params=params)
        data = response.json()
        if "results" in data and len(data["results"]) > 0:
            weather = data["results"][0]["daily"][0]
            return {
                "max_temp": float(weather["high"]),
                "min_temp": float(weather["low"]),
                "pm25": None  # 心知天气免费版不提供PM2.5数据，需要其他API
            }
    except Exception as e:
        print(f"获取{city_name}天气数据失败：{e}")
    return None

# 获取空气质量数据（使用AQI API，需要注册获取免费API Key）
def get_air_quality_data(city_name, api_key):
    url = f"https://api.waqi.info/feed/{city_name}/"
    params = {"token": api_key}
    try:
        response = requests.get(url, params=params)
        data = response.json()
        if data["status"] == "ok":
            return {
                "pm25": data["data"]["iaqi"]["pm25"]["v"]
            }
    except Exception as e:
        print(f"获取{city_name}空气质量数据失败：{e}")
    return None

# 城市基础数据（包含房价、三甲医院、交通等信息，实际使用时可从数据库或其他API获取）
cities_basic_data = [
    {"name": "昆明", "avg_temp": 16.5, "avg_price": 11000, "top_hospitals": 5, "has_high_speed_rail": True, "has_airport": True},
    {"name": "成都", "avg_temp": 16.2, "avg_price": 13000, "top_hospitals": 8, "has_high_speed_rail": True, "has_airport": True},
    {"name": "杭州", "avg_temp": 17.8, "avg_price": 28000, "top_hospitals": 6, "has_high_speed_rail": True, "has_airport": True},
    {"name": "厦门", "avg_temp": 20.9, "avg_price": 45000, "top_hospitals": 4, "has_high_speed_rail": True, "has_airport": True},
    {"name": "青岛", "avg_temp": 12.7, "avg_price": 18000, "top_hospitals": 5, "has_high_speed_rail": True, "has_airport": True},
    {"name": "珠海", "avg_temp": 22.4, "avg_price": 22000, "top_hospitals": 3, "has_high_speed_rail": True, "has_airport": True},
    {"name": "烟台", "avg_temp": 12.5, "avg_price": 9000, "top_hospitals": 3, "has_high_speed_rail": True, "has_airport": True},
    {"name": "威海", "avg_temp": 12.3, "avg_price": 7000, "top_hospitals": 2, "has_high_speed_rail": True, "has_airport": True},
    {"name": "桂林", "avg_temp": 19.1, "avg_price": 8500, "top_hospitals": 3, "has_high_speed_rail": True, "has_airport": True},
    {"name": "贵阳", "avg_temp": 15.3, "avg_price": 9500, "top_hospitals": 4, "has_high_speed_rail": True, "has_airport": True},
]

# 筛选参数（可根据需要修改）
筛选条件 = {
    "min_avg_temp": 15,        # 年均气温最低值
    "max_avg_temp": 25,        # 年均气温最高值
    "max_max_temp": 32,        # 最高气温最高值
    "min_min_temp": 0,         # 最低气温最低值
    "max_pm25": 35,            # 年均PM2.5最高值
    "min_avg_price": 6000,     # 平均房价最低值
    "max_avg_price": 12000,    # 平均房价最高值
    "min_top_hospitals": 2,    # 三甲医院最少数量
    "need_high_speed_rail": True,  # 需要高铁
    "need_airport": True           # 需要机场
}

# 筛选宜居城市
def filter_livable_cities(cities, conditions, weather_api_key=None, air_api_key=None):
    livable_cities = []
    for city in cities:
        # 获取实时天气数据（如果提供了API Key）
        weather_data = None
        if weather_api_key:
            weather_data = get_weather_data(city["name"], weather_api_key)
        
        # 获取空气质量数据（如果提供了API Key）
        air_data = None
        if air_api_key:
            air_data = get_air_quality_data(city["name"], air_api_key)
        
        # 合并数据
        city_data = city.copy()
        if weather_data:
            city_data.update(weather_data)
        if air_data:
            city_data.update(air_data)
        
        # 检查是否符合所有条件
        if (
            conditions["min_avg_temp"] <= city_data["avg_temp"] <= conditions["max_avg_temp"] and
            ("max_temp" not in city_data or city_data["max_temp"] <= conditions["max_max_temp"]) and
            ("min_temp" not in city_data or city_data["min_temp"] >= conditions["min_min_temp"]) and
            ("pm25" not in city_data or city_data["pm25"] <= conditions["max_pm25"]) and
            conditions["min_avg_price"] <= city_data["avg_price"] <= conditions["max_avg_price"] and
            city_data["top_hospitals"] >= conditions["min_top_hospitals"] and
            city_data["has_high_speed_rail"] == conditions["need_high_speed_rail"] and
            city_data["has_airport"] == conditions["need_airport"]
        ):
            livable_cities.append(city_data)
    return livable_cities

# 主函数
def main():
    print("中国宜居城市筛选工具")
    print("=" * 50)
    
    # 提示用户输入API Key（可选）
    weather_api_key = input("请输入心知天气API Key（可选，留空则使用模拟数据）：").strip()
    air_api_key = input("请输入AQI API Key（可选，留空则使用模拟数据）：").strip()
    
    # 执行筛选
    result = filter_livable_cities(cities_basic_data, 筛选条件, weather_api_key, air_api_key)
    
    # 输出结果
    print("\n符合条件的宜居城市：")
    print("-" * 50)
    for city in result:
        print(f"城市：{city['name']}")
        print(f"  年均气温：{city['avg_temp']}℃")
        if "max_temp" in city:
            print(f"  最高气温：{city['max_temp']}℃")
        if "min_temp" in city:
            print(f"  最低气温：{city['min_temp']}℃")
        if "pm25" in city:
            print(f"  PM2.5：{city['pm25']}μg/m³")
        print(f"  平均房价：{city['avg_price']}元/㎡")
        print(f"  三甲医院数量：{city['top_hospitals']}家")
        print(f"  有高铁：{'是' if city['has_high_speed_rail'] else '否'}")
        print(f"  有机场：{'是' if city['has_airport'] else '否'}")
        print()
    
    print(f"共找到 {len(result)} 个符合条件的宜居城市。")
    
    # 提示用户如何获取API Key
    print("\n提示：")
    print("1. 心知天气API Key可通过注册心知天气账号获取：https://www.seniverse.com/")
    print("2. AQI API Key可通过注册AQI账号获取：https://aqicn.org/data-platform/token/")
    print("3. 房价、三甲医院等数据需要从其他渠道获取，本示例使用模拟数据。")

if __name__ == "__main__":
    main()