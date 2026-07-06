"""Seed initial data for development and testing."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.company import Company
from app.models.product import Product


async def seed_initial_data(db: AsyncSession):
    """Populate database with Shuangjie Electric and competitors."""
    # Check if data already exists
    result = await db.execute(select(Company).limit(1))
    if result.scalar_one_or_none():
        print("[Seed] Data already exists, skipping.")
        return

    print("[Seed] Seeding initial data...")

    # --- 双杰电气 (Shuangjie Electric / SOJO) ---
    shuangjie = Company(
        name="Shuangjie Electric (SOJO)",
        name_cn="双杰电气",
        description="双杰电气是一家专注于 solid-insulated 固体绝缘开关柜、环网柜、箱式变电站等配电设备的上市公司。在 SF6-free 和环保气体绝缘技术方面处于行业领先地位。",
        website="https://www.sojoline.com",
        is_competitor=False,
    )
    db.add(shuangjie)
    await db.flush()

    db.add_all([
        Product(
            company_id=shuangjie.id,
            name="Solid-Insulated RMU",
            name_cn="固体绝缘环网柜",
            category="环网柜",
            technical_params={
                "额定电压": "12kV",
                "额定电流": "630A",
                "绝缘介质": "固体绝缘（环氧树脂）",
                "SF6用量": "0kg（SF6-free）",
                "额定短路开断电流": "20kA",
                "防护等级": "IP67",
                "工作温度": "-40°C ~ +70°C",
                "环保特性": "无SF6、无温室气体排放",
            },
            certifications=["ISO9001", "ISO14001", "GB/T 3906-2020", "DL/T 404-2018"],
            description="固体绝缘环网柜，采用环氧树脂固体绝缘材料替代SF6气体，环保无污染。",
        ),
        Product(
            company_id=shuangjie.id,
            name="SF6-Free RMU",
            name_cn="SF6-free环保气体绝缘环网柜",
            category="环网柜",
            technical_params={
                "额定电压": "12kV",
                "额定电流": "630A",
                "绝缘介质": "环保气体（干燥空气/N2）",
                "SF6用量": "0kg（SF6-free）",
                "额定短路开断电流": "20kA",
                "防护等级": "IP67",
                "年漏气率": "<0.1%",
                "环保特性": "GWP=0（零温室效应）",
            },
            certifications=["ISO9001", "ISO14001", "GB/T 3906-2020"],
            description="环保气体绝缘环网柜，使用干燥空气/N2替代SF6，零温室效应。",
        ),
        Product(
            company_id=shuangjie.id,
            name="Intelligent RMU",
            name_cn="智能型固体绝缘环网柜",
            category="环网柜",
            technical_params={
                "额定电压": "12kV",
                "额定电流": "630A",
                "绝缘介质": "固体绝缘",
                "SF6用量": "0kg",
                "智能化功能": "远程监控、故障定位、SCADA接口",
                "通信协议": "IEC 61850 / Modbus / DLT645",
                "传感器": "温度、湿度、局部放电在线监测",
            },
            certifications=["ISO9001", "ISO14001", "IEC 61850"],
            description="智能型固体绝缘环网柜，集成在线监测和远程通信功能。",
        ),
    ])
    await db.flush()

    # --- 正泰电器 (CHINT) ---
    zhengtai = Company(
        name="CHINT Electric",
        name_cn="正泰电器",
        description="正泰电器是中国领先的低压电器和配电设备制造商，产品线涵盖开关柜、断路器、变压器等。",
        website="https://www.chint.com",
        is_competitor=True,
    )
    db.add(zhengtai)
    await db.flush()

    db.add_all([
        Product(
            company_id=zhengtai.id,
            name="Gas-Insulated RMU",
            name_cn="气体绝缘环网柜",
            category="环网柜",
            technical_params={
                "额定电压": "12kV",
                "额定电流": "630A",
                "绝缘介质": "SF6气体",
                "SF6用量": "约3kg",
                "额定短路开断电流": "20kA",
                "防护等级": "IP65",
            },
            certifications=["ISO9001", "GB/T 3906-2020"],
            description="传统SF6气体绝缘环网柜，产品成熟度高。",
        ),
        Product(
            company_id=zhengtai.id,
            name="Smart Low-Voltage Cabinet",
            name_cn="智能低压配电柜",
            category="配电柜",
            technical_params={
                "额定电压": "0.4kV",
                "额定电流": "3200A",
                "智能功能": "远程监控、能效管理",
                "通信协议": "Modbus RTU/TCP",
            },
            certifications=["ISO9001", "CCC认证"],
            description="智能低压配电柜，支持能效管理和远程通信。",
        ),
    ])
    await db.flush()

    # --- 平高集团 (Pinggao) ---
    pinggao = Company(
        name="Pinggao Group",
        name_cn="平高集团",
        description="平高集团是高压开关设备制造商，产品包括高压断路器、GIS、开关柜等。",
        website="https://www.pinggao.com",
        is_competitor=True,
    )
    db.add(pinggao)
    await db.flush()

    db.add_all([
        Product(
            company_id=pinggao.id,
            name="High-Voltage GIS",
            name_cn="高压气体绝缘封闭开关设备(GIS)",
            category="GIS",
            technical_params={
                "额定电压": "126kV ~ 252kV",
                "绝缘介质": "SF6气体",
                "SF6用量": "约50kg（126kV等级）",
                "额定电流": "3150A",
                "防护等级": "IP65",
            },
            certifications=["ISO9001", "ISO14001", "GB 7674-2020"],
            description="高压气体绝缘封闭开关设备，使用SF6气体绝缘。",
        ),
        Product(
            company_id=pinggao.id,
            name="Medium-Voltage Switchgear",
            name_cn="中压开关柜",
            category="开关柜",
            technical_params={
                "额定电压": "12kV ~ 40.5kV",
                "额定电流": "1250A ~ 3150A",
                "绝缘介质": "SF6 / 空气",
                "额定短路开断电流": "31.5kA ~ 40kA",
            },
            certifications=["ISO9001", "GB/T 3906-2020"],
            description="中压开关柜，覆盖12kV到40.5kV电压等级。",
        ),
    ])
    await db.flush()

    # --- 西电集团 (XD Group) ---
    xidian = Company(
        name="XD Group",
        name_cn="西电集团",
        description="中国西电集团是输配电设备制造企业，产品涵盖变压器、开关设备、电力电子等。",
        website="https://www.xd.com.cn",
        is_competitor=True,
    )
    db.add(xidian)
    await db.flush()

    db.add_all([
        Product(
            company_id=xidian.id,
            name="High-Voltage Circuit Breaker",
            name_cn="高压断路器",
            category="断路器",
            technical_params={
                "额定电压": "126kV ~ 1100kV",
                "额定电流": "3150A ~ 6300A",
                "绝缘介质": "SF6气体",
                "额定短路开断电流": "50kA ~ 63kA",
            },
            certifications=["ISO9001", "ISO14001", "GB 1984-2014"],
            description="高压SF6断路器，覆盖126kV至1100kV电压等级。",
        ),
        Product(
            company_id=xidian.id,
            name="Eco-Friendly GIS",
            name_cn="环保型GIS",
            category="GIS",
            technical_params={
                "额定电压": "126kV",
                "绝缘介质": "环保混合气体（SF6/N2混合）",
                "SF6减排比例": "70%",
                "额定电流": "2000A",
                "环保特性": "SF6使用量减少70%",
            },
            certifications=["ISO9001", "ISO14001"],
            description="环保型GIS，采用SF6/N2混合气体，减少SF6用量70%。",
        ),
    ])
    await db.flush()

    print(f"[Seed] Created {Company.__tablename__}: {Company.__name__}")
    print(f"[Seed] Seeded: 双杰电气 + 3 competitors with products.")
