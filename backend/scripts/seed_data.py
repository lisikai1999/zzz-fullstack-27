import sys
import os
import random
import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, SessionLocal, Base
from app.models import TextEntry, TopicCluster, Alert
from app.services.sentiment_service import sentiment_analyzer
from app.services.topic_service import TopicClusteringService
from app.services.trend_service import TrendService

TEMPLATES = {
    "ai_positive": [
        "国产大模型技术突破令人振奋，{company}发布的新模型性能超越预期",
        "人工智能在医疗领域的应用非常令人满意，诊断准确率提升明显",
        "AI辅助编程工具太好用了，开发效率提升了好几倍，强烈推荐",
        "{company}的AI产品体验出色，语义理解能力非常强大",
        "这次人工智能大会上展示的技术真是令人惊艳，未来可期",
        "AI技术让生活越来越便捷，智能家居的体验非常满意",
        "深度学习在自动驾驶领域的突破令人兴奋，安全性大幅提升",
        "自然语言处理技术进步太大了，机器翻译质量已经非常优秀",
    ],
    "ai_neutral": [
        "AI技术发展日新月异，行业变化值得持续关注",
        "{company}宣布新一轮AI战略调整，具体效果有待观察",
        "人工智能在教育领域的应用逐步深入，各方看法不一",
        "AI行业人才需求旺盛，薪资水平保持较高水平",
    ],
    "food_negative": [
        "{brand}被曝光使用过期原料，消费者表示非常失望和愤怒",
        "食品监管部门不作为，{brand}食品安全问题屡禁不止，令人担忧",
        "买的{brand}产品吃出异物，太恶心了，已经投诉举报",
        "{brand}虚假宣传被罚款，产品质量根本不合格，欺骗消费者",
        "多名消费者反映{brand}产品变质，厂家却推诿责任，令人愤怒",
        "食品添加剂超标问题严重，{brand}这种企业就是在坑人",
        "{brand}的食品安全事件令人后怕，以后再也不敢买了",
        "曝光！{brand}工厂卫生条件糟糕，生产环境触目惊心",
    ],
    "food_neutral": [
        "{brand}发布新品，市场反响尚需时间检验",
        "食品行业新规即将实施，各企业正在调整生产标准",
    ],
    "car_positive": [
        "试驾了{brand}的新能源车，续航和加速都很满意，性价比超高",
        "{brand}电动车的智能座舱体验非常好，科技感十足",
        "新能源汽车充电越来越方便了，{brand}的超充技术令人振奋",
        "{brand}月销量再创新高，国产电动车越来越强大",
    ],
    "car_negative": [
        "{brand}电动车冬季续航缩水严重，和宣传严重不符，太失望了",
        "{brand}新车频繁出现质量问题，售后态度还极其敷衍",
        "新能源车保值率低得可怕，{brand}二手车价格几乎腰斩",
    ],
    "car_neutral": [
        "新能源汽车市场竞争加剧，各品牌新车不断发布",
        "{brand}公布新一代电池技术路线图，量产时间待定",
        "充电桩建设进展稳步推进，覆盖率逐步提升",
    ],
    "edu_positive": [
        "教育双减政策效果显著，孩子终于有时间发展兴趣爱好了",
        "新的课程改革方向很好，素质教育终于落到实处",
    ],
    "edu_negative": [
        "教育内卷越来越严重，孩子压力太大了，令人担忧",
        "学区房政策变来变去，家长们非常焦虑和不满",
        "课外辅导取消后优质教育资源更加不公平，令人失望",
        "高考改革方案争议不断，很多家长表示担忧和反对",
    ],
    "edu_neutral": [
        "教育部发布新学期教学指导意见，各地学校陆续落实",
        "职业教育发展受到重视，相关政策正在完善中",
    ],
    "house_negative": [
        "房价还在跌，之前高位买房的人真的亏惨了，太后悔了",
        "房贷利率虽然降了，但收入也降了，还贷压力依然很大",
        "开发商暴雷不断，烂尾楼业主维权无门，令人绝望",
        "二手房挂牌量激增，有价无市，卖房比登天还难",
        "房地产市场持续低迷，开发商降价促销效果也不理想",
    ],
    "house_neutral": [
        "各地陆续出台房地产调控新政，市场观望情绪浓厚",
        "住房公积金政策调整，贷款额度有所提高",
    ],
    "entertainment_positive": [
        "这部国产电影太精彩了，剧情演技都满分，强烈推荐",
        "演唱会现场气氛太好了，值回票价，非常开心",
        "{artist}的新专辑每首歌都很好听，制作非常用心",
        "这季综艺节目创意十足，笑点密集，看得很愉快",
    ],
    "entertainment_neutral": [
        "新片定档信息公布，影迷们表示期待",
        "{artist}官宣新行程，粉丝群体反应各异",
    ],
}

COMPANIES = ["百度", "阿里", "腾讯", "华为", "字节跳动", "科大讯飞", "商汤科技"]
FOOD_BRANDS = ["某知名乳企", "某连锁餐饮", "某零食品牌", "某饮料品牌", "某速食品牌"]
CAR_BRANDS = ["比亚迪", "蔚来", "小鹏", "理想", "特斯拉", "问界", "极氪"]
ARTISTS = ["某流量歌手", "某实力演员", "某乐队", "某说唱歌手"]
SOURCES = ["weibo", "weibo", "weibo", "weibo", "wechat", "wechat", "news", "news", "forum", "forum", "forum"]
AUTHORS_PREFIX = ["用户", "网友", "博主", "评论员", "业内人士", "消费者", "车主", "家长", "观众", "粉丝"]


def random_time(days_back=30):
    now = datetime.datetime.utcnow()
    delta = datetime.timedelta(
        days=random.randint(0, days_back),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
    )
    return now - delta


def fill_template(template, topic):
    if "{company}" in template:
        return template.format(company=random.choice(COMPANIES))
    if "{brand}" in template:
        if "食品" in template or "产品" in template or "曝光" in template or "添加" in template or "工厂" in template:
            return template.format(brand=random.choice(FOOD_BRANDS))
        if "电动" in template or "续航" in template or "充电" in template or "新车" in template or "月销" in template or "电池" in template or "试驾" in template or "座舱" in template:
            return template.format(brand=random.choice(CAR_BRANDS))
        return template.format(brand=random.choice(FOOD_BRANDS))
    if "{artist}" in template:
        return template.format(artist=random.choice(ARTISTS))
    return template


def generate_entries():
    entries = []
    topic_configs = [
        ("ai_positive", 50), ("ai_neutral", 20),
        ("food_negative", 55), ("food_neutral", 10),
        ("car_positive", 35), ("car_negative", 30), ("car_neutral", 20),
        ("edu_positive", 15), ("edu_negative", 40), ("edu_neutral", 15),
        ("house_negative", 50), ("house_neutral", 15),
        ("entertainment_positive", 40), ("entertainment_neutral", 15),
    ]

    for topic_key, count in topic_configs:
        templates = TEMPLATES[topic_key]
        for _ in range(count):
            template = random.choice(templates)
            content = fill_template(template, topic_key)
            author = f"{random.choice(AUTHORS_PREFIX)}{random.randint(1000, 9999)}"
            entries.append({
                "content": content,
                "source": random.choice(SOURCES),
                "author": author,
                "publish_time": random_time(30),
                "parent_id": None,
                "propagation_type": None,
            })

    return entries


def generate_propagation(entries, db_entries):
    propagation_entries = []
    root_candidates = random.sample(range(len(db_entries)), min(25, len(db_entries)))

    for root_idx in root_candidates:
        root = db_entries[root_idx]
        chain_depth = random.randint(2, 5)
        chain_breadth = random.randint(1, 4)

        current_parents = [root]
        for depth in range(chain_depth):
            new_parents = []
            for parent in current_parents:
                n_children = random.randint(1, chain_breadth)
                for _ in range(n_children):
                    base_time = parent.publish_time
                    child_time = base_time + datetime.timedelta(
                        hours=random.randint(1, 12),
                        minutes=random.randint(0, 59),
                    )
                    prop_type = random.choice(["repost", "repost", "quote"])
                    if prop_type == "quote":
                        prefix = random.choice(["转发并评论：", "引用：", "//"])
                        content = f"{prefix}{parent.content[:20]}... 说得对"
                    else:
                        content = parent.content

                    author = f"{random.choice(AUTHORS_PREFIX)}{random.randint(1000, 9999)}"
                    propagation_entries.append({
                        "content": content,
                        "source": parent.source,
                        "author": author,
                        "publish_time": child_time,
                        "parent_id": parent.id,
                        "propagation_type": prop_type,
                    })
                    new_parents.append(None)  # placeholder
            current_parents_next = []
            break  # simplified: only one level deep per iteration

    return propagation_entries


def main():
    os.makedirs(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"), exist_ok=True)

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    print("生成基础文本数据...")
    raw_entries = generate_entries()
    db_entries = []
    for e in raw_entries:
        entry = TextEntry(**e)
        db.add(entry)
        db_entries.append(entry)
    db.commit()
    for e in db_entries:
        db.refresh(e)

    print(f"已生成 {len(db_entries)} 条基础文本")

    print("生成传播链数据...")
    root_candidates = random.sample(db_entries, min(25, len(db_entries)))
    prop_count = 0
    for root in root_candidates:
        depth = random.randint(1, 3)
        parents = [root]
        for d in range(depth):
            new_parents = []
            for parent in parents:
                n_children = random.randint(1, 3)
                for _ in range(n_children):
                    child_time = parent.publish_time + datetime.timedelta(
                        hours=random.randint(1, 24),
                        minutes=random.randint(0, 59),
                    )
                    prop_type = random.choice(["repost", "repost", "quote"])
                    if prop_type == "quote":
                        content = f"转发评论：{parent.content[:30]}... 同感"
                    else:
                        content = parent.content

                    child = TextEntry(
                        content=content,
                        source=parent.source,
                        author=f"{random.choice(AUTHORS_PREFIX)}{random.randint(1000, 9999)}",
                        publish_time=child_time,
                        parent_id=parent.id,
                        propagation_type=prop_type,
                    )
                    db.add(child)
                    db.flush()
                    new_parents.append(child)
                    prop_count += 1
            parents = new_parents
    db.commit()
    print(f"已生成 {prop_count} 条传播数据")

    print("运行情感分析...")
    all_entries = db.query(TextEntry).all()
    for entry in all_entries:
        label, score = sentiment_analyzer.analyze(entry.content)
        entry.sentiment_label = label
        entry.sentiment_score = score
    db.commit()
    print("情感分析完成")

    print("运行话题聚类...")
    topic_service = TopicClusteringService(db)
    clusters = topic_service.run_clustering(n_clusters=6)
    print(f"聚类完成，共 {len(clusters)} 个话题")

    print("检测预警...")
    trend_service = TrendService(db)
    alerts = trend_service.check_alerts()
    print(f"生成 {len(alerts)} 条预警")

    total = db.query(TextEntry).count()
    pos = db.query(TextEntry).filter(TextEntry.sentiment_label == "positive").count()
    neu = db.query(TextEntry).filter(TextEntry.sentiment_label == "neutral").count()
    neg = db.query(TextEntry).filter(TextEntry.sentiment_label == "negative").count()

    print(f"\n=== 数据统计 ===")
    print(f"总文本数: {total}")
    print(f"正面: {pos} | 中性: {neu} | 负面: {neg}")
    print(f"话题数: {len(clusters)}")
    print(f"预警数: {len(alerts)}")
    print("种子数据生成完毕！")

    db.close()


if __name__ == "__main__":
    main()
