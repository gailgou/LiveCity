# 中国宜居城市筛选器
import requests
import json

# 城市列表（可扩展）
cities = ["成都", "昆明", "珠海", "厦门", "贵阳", "烟台", "威海", "中山"]

# 模拟数据：房价、三甲医院、高铁机场信息（实际使用时需要从可靠来源获取）
city_supplementary_data = {
    "成都": {"avg_price": 15000, "top_hospitals": 30, "has_high_speed_rail": True, "has_airport": True},
    "昆明": {"avg_price": 12000, "top_hospitals": 20, "has_high_speed_rail": True, "has_airport": True},
    "珠海": {"avg_price": 20000, "top_hospitals": 15, "has_high_speed_rail": True, "has_airport": True},
    "厦门": {"avg_price": 45000, "top_hospitals": 12, "has_high_speed_rail": True, "has_airport": True},
    "贵阳": {"avg_price": 9000, "top_hospitals": 18, "has_high_speed_rail": True, "has_airport": True},
    "烟台": {"avg_price": 8000, "top_hospitals": 8, "has_high_speed_rail": True, "has_airport": True},
    "威海": {"avg_price": 7000, "top_hospitals": 6, "has_high_speed_rail": True, "has_airport": True},
    "中山": {"avg_price": 11000, "top_hospitals": 5, "has_high_speed_rail": True, "has_airport": False}
}

def get_weather_data(city_name):
    """
    从免费天气API获取城市的天气和空气质量数据
    使用极速数据API（需要注册获取API Key）
    实际使用时请替换为自己的API Key
    """
    # 极速数据API配置（免费注册获取API Key）
    api_key = "your_api_key_here"  # 请替换为实际的API Key
    url = f"https://api.jisuapi.com/weather/query?appkey={api_key}&city={city_name}"
    
    try:
        response = requests.get(url)
        data = json.loads(response.text)
        
        if data["status"] == "0":
            weather_info = data["result"]
            # 提取需要的数据
            temp = float(weather_info["temp"])
            max_temp = float(weather_info["temphigh"])
            min_temp = float(weather_info["templow"])
            
            # 获取空气质量数据
            aqi_url = f"https://api.jisuapi.com/aqis/query?appkey={api_key}&city={city_name}"
            aqi_response = requests.get(aqi_url)
            aqi_data = json.loads(aqi_response.text)
            
            if aqi_data["status"] == "0":
                pm25 = int(aqi_data["result"][0]["pm2_5"])
            else:
                pm25 = 50  # 默认值
            
            return {
                "name": city_name,
                "avg_temp": temp,  # 这里使用当前气温作为示例，实际应该使用年均气温
                "max_temp": max_temp,
                "min_temp": min_temp,
                "pm25": pm25
            }
        else:
            print(f"获取{city_name}天气数据失败: {data['msg']}")
            return None
    except Exception as e:
        print(f"获取{city_name}天气数据时发生错误: {str(e)}")
        return None

def get_city_data():
    """
    获取所有城市的完整数据（天气+补充数据）
    """
    city_data = []
    
    for city in cities:
        # 获取天气数据
        weather_data = get_weather_data(city)
        if not weather_data:
            continue
        
        # 添加补充数据
        supplementary_data = city_supplementary_data.get(city, {})
        weather_data.update(supplementary_data)
        
        city_data.append(weather_data)
    
    return city_data

def filter_livable_cities(
    city_data,
    avg_temp_range=(15, 25),
    max_temp_limit=32,
    min_temp_limit=0,
    pm25_limit=35,
    price_range=(6000, 12000),
    min_top_hospitals=2,
    require_high_speed_rail=True,
    require_airport=True
):
    """
    筛选符合宜居条件的中国城市
    
    参数:
    city_data: 城市数据列表
    avg_temp_range: 年均气温范围 (最低, 最高), 默认(15, 25)
    max_temp_limit: 最高气温限制, 默认32
    min_temp_limit: 最低气温限制, 默认0
    pm25_limit: 年均PM2.5限制, 默认35
    price_range: 平均房价范围 (最低, 最高), 默认(6000, 12000)
    min_top_hospitals: 三甲医院数量下限, 默认2
    require_high_speed_rail: 是否需要高铁, 默认True
    require_airport: 是否需要机场, 默认True
    
    返回:
    符合条件的城市列表
    """
    livable_cities = []
    
    for city in city_data:
        # 检查气温条件
        if not (avg_temp_range[0] <= city["avg_temp"] <= avg_temp_range[1]):
            continue
        if city["max_temp"] > max_temp_limit:
            continue
        if city["min_temp"] < min_temp_limit:
            continue
        
        # 检查空气质量
        if city["pm25"] > pm25_limit:
            continue
        
        # 检查房价
        if not (price_range[0] <= city["avg_price"] <= price_range[1]):
            continue
        
        # 检查三甲医院数量
        if city["top_hospitals"] < min_top_hospitals:
            continue
        
        # 检查交通条件
        if require_high_speed_rail and not city["has_high_speed_rail"]:
            continue
        if require_airport and not city["has_airport"]:
            continue
        
        # 所有条件都满足
        livable_cities.append(city["name"])
    
    return livable_cities

def main():
    print("中国宜居城市筛选器")
    print("=" * 30)
    
    # 获取城市数据
    print("\n正在获取城市数据...")
    city_data = get_city_data()
    
    if not city_data:
        print("无法获取城市数据，请检查API Key是否正确或网络连接是否正常")
        return
    
    # 默认筛选条件
    print("\n默认筛选条件:")
    print("- 年均气温: 15-25℃")
    print("- 最高气温: ≤32℃")
    print("- 最低气温: ≥0℃")
    print("- 年均PM2.5: ≤35μg/m³")
    print("- 平均房价: 6000-12000元/㎡")
    print("- 三甲医院: >2家")
    print("- 交通: 有高铁和机场")
    
    result = filter_livable_cities(city_data)
    print(f"\n符合条件的城市: {result}")
    
    # 示例：修改参数筛选
    print("\n\n修改参数筛选示例:")
    print("- 年均气温: 10-20℃")
    print("- 最高气温: ≤31℃")
    print("- 最低气温: ≥-5℃")
    print("- 年均PM2.5: ≤35μg/m³")
    print("- 平均房价: 6000-10000元/㎡")
    print("- 三甲医院: >5家")
    print("- 交通: 有高铁和机场")
    
    result2 = filter_livable_cities(
        city_data,
        avg_temp_range=(10, 20),
        max_temp_limit=31,
        min_temp_limit=-5,
        price_range=(6000, 10000),
        min_top_hospitals=5
    )
    print(f"\n符合条件的城市: {result2}")

if __name__ == "__main__":
    main()