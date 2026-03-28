"""
Agent Billing Gateway - AI Agent变现中间层
为数字员工产品提供统一的计费、追踪和Affiliate变现能力
"""
import os
import json
import hashlib
import time
from datetime import datetime, timedelta
from pathlib import Path
from flask import Flask, request, jsonify, redirect, render_template_string

app = Flask(__name__)

# ========== 数据层 (Vercel用/tmp, 本地用本地目录) ==========
DATA_DIR = "/tmp/abg_data" if os.environ.get("VERCEL") else str(Path(__file__).parent / "data")
os.makedirs(DATA_DIR, exist_ok=True)

def _db_path(name):
    return os.path.join(DATA_DIR, f"{name}.json")

def _load(name, default=None):
    p = _db_path(name)
    if os.path.exists(p):
        with open(p, "r", encoding="utf-8") as f:
            return json.load(f)
    return default if default is not None else {}

def _save(name, data):
    p = _db_path(name)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ========== 产品注册表 ==========
PRODUCTS = {
    "cuicuitong": {
        "name": "催催通 - AI智能收款助手",
        "url": "https://cuicuitong.vercel.app",
        "category": "财务工具",
        "price_monthly": 99,
        "affiliate_rate": 0.20,
        "description": "中小企业应收账款催收，AI自动生成递进式催款文案+邮件发送"
    },
    "ai-receptionist": {
        "name": "AI Receptionist - 智能接待员",
        "url": "https://ai-receptionist-gilt-ten.vercel.app",
        "category": "客服工具",
        "price_monthly": 299,
        "affiliate_rate": 0.20,
        "description": "本地服务门店7x24小时AI接待，微信/电话自动应答+预约管理"
    },
    "compliance-forge": {
        "name": "合规Forge - 隐私政策生成器",
        "url": "https://compliance-forge-iota.vercel.app",
        "category": "合规工具",
        "price_monthly": 149,
        "affiliate_rate": 0.15,
        "description": "一键生成隐私政策、DPIA报告，满足PIPL/APP审核要求"
    },
    "priceprompter": {
        "name": "PricePrompter Cloud - AI成本优化",
        "url": "https://priceprompter-cloud.vercel.app",
        "category": "成本优化",
        "price_monthly": 199,
        "affiliate_rate": 0.20,
        "description": "AI模型调用成本智能优化，语义缓存+智能路由，节省30-60%费用"
    },
    "vetclaw": {
        "name": "VetClaw - 宠物诊所AI助手",
        "url": "https://vetclaw.vercel.app",
        "category": "行业工具",
        "price_monthly": 199,
        "affiliate_rate": 0.20,
        "description": "宠物诊所智能问诊+病历管理+疫苗提醒，解放兽医时间"
    },
    "legal-consult": {
        "name": "LegalConsult AI - 法律咨询助手",
        "url": "https://legal-consult-ai.vercel.app",
        "category": "法律工具",
        "price_monthly": 249,
        "affiliate_rate": 0.15,
        "description": "合同审查+法律问答+诉讼时效检查，中小企业法务利器"
    }
}

# ========== 首页 ==========
@app.route("/")
def index():
    return jsonify({
        "service": "Agent Billing Gateway",
        "version": "1.0.0",
        "products": len(PRODUCTS),
        "endpoints": {
            "GET /api/products": "产品列表",
            "GET /api/affiliate/<product_id>": "生成Affiliate链接",
            "GET /track/<link_id>": "点击追踪(自动跳转)",
            "GET /api/stats": "全局统计",
            "GET /api/stats/<product_id>": "产品统计",
            "POST /api/conversion": "记录转化",
            "GET /dashboard": "管理面板"
        }
    })

# ========== 产品列表 ==========
@app.route("/api/products")
def list_products():
    return jsonify({
        "products": PRODUCTS,
        "total": len(PRODUCTS),
        "monthly_total": sum(p["price_monthly"] for p in PRODUCTS.values())
    })

# ========== Affiliate链接生成 ==========
@app.route("/api/affiliate/<product_id>")
def generate_affiliate_link(product_id):
    if product_id not in PRODUCTS:
        return jsonify({"error": f"产品 {product_id} 不存在"}), 404
    
    product = PRODUCTS[product_id]
    ref = request.args.get("ref", "default")
    
    # 生成唯一追踪ID
    raw = f"{product_id}:{ref}:{time.time()}"
    link_id = hashlib.md5(raw.encode()).hexdigest()[:12]
    
    # 保存链接记录
    links = _load("affiliate_links", {})
    links[link_id] = {
        "product_id": product_id,
        "ref": ref,
        "target_url": product["url"],
        "created_at": datetime.now().isoformat(),
        "clicks": 0,
        "conversions": 0
    }
    _save("affiliate_links", links)
    
    base_url = request.host_url.rstrip("/")
    tracking_url = f"{base_url}/track/{link_id}"
    
    return jsonify({
        "link_id": link_id,
        "product": product["name"],
        "tracking_url": tracking_url,
        "target_url": product["url"],
        "affiliate_rate": product["affiliate_rate"],
        "ref": ref
    })

# ========== 点击追踪 ==========
@app.route("/track/<link_id>")
def track_click(link_id):
    links = _load("affiliate_links", {})
    if link_id not in links:
        return redirect("https://clawhub.com")
    
    link = links[link_id]
    link["clicks"] += 1
    link["last_click"] = datetime.now().isoformat()
    links[link_id] = link
    _save("affiliate_links", links)
    
    # 更新产品全局点击统计
    stats = _load("click_stats", {})
    pid = link["product_id"]
    if pid not in stats:
        stats[pid] = {"clicks": 0, "daily": {}}
    stats[pid]["clicks"] += 1
    today = datetime.now().strftime("%Y-%m-%d")
    stats[pid]["daily"][today] = stats[pid]["daily"].get(today, 0) + 1
    _save("click_stats", stats)
    
    return redirect(link["target_url"])

# ========== 记录转化 ==========
@app.route("/api/conversion", methods=["POST"])
def record_conversion():
    data = request.get_json()
    if not data or "link_id" not in data:
        return jsonify({"error": "需要link_id参数"}), 400
    
    link_id = data["link_id"]
    amount = data.get("amount", 0)
    
    links = _load("affiliate_links", {})
    if link_id not in links:
        return jsonify({"error": f"链接 {link_id} 不存在"}), 404
    
    link = links[link_id]
    link["conversions"] += 1
    link["total_revenue"] = link.get("total_revenue", 0) + amount
    links[link_id] = link
    _save("affiliate_links", links)
    
    product = PRODUCTS.get(link["product_id"], {})
    commission = amount * product.get("affiliate_rate", 0)
    
    return jsonify({
        "status": "recorded",
        "link_id": link_id,
        "product": link["product_id"],
        "amount": amount,
        "commission": commission
    })

# ========== 统计 ==========
@app.route("/api/stats")
def global_stats():
    links = _load("affiliate_links", {})
    stats = _load("click_stats", {})
    
    total_clicks = sum(l.get("clicks", 0) for l in links.values())
    total_conversions = sum(l.get("conversions", 0) for l in links.values())
    total_revenue = sum(l.get("total_revenue", 0) for l in links.values())
    total_commission = sum(
        l.get("total_revenue", 0) * PRODUCTS.get(l["product_id"], {}).get("affiliate_rate", 0)
        for l in links.values()
    )
    
    conversion_rate = (total_conversions / total_clicks * 100) if total_clicks > 0 else 0
    
    return jsonify({
        "total_links": len(links),
        "total_clicks": total_clicks,
        "total_conversions": total_conversions,
        "total_revenue": round(total_revenue, 2),
        "total_commission": round(total_commission, 2),
        "conversion_rate": f"{conversion_rate:.1f}%",
        "products": {
            pid: {
                "name": p["name"],
                "clicks": stats.get(pid, {}).get("clicks", 0),
                "price_monthly": p["price_monthly"]
            }
            for pid, p in PRODUCTS.items()
        }
    })

@app.route("/api/stats/<product_id>")
def product_stats(product_id):
    if product_id not in PRODUCTS:
        return jsonify({"error": f"产品 {product_id} 不存在"}), 404
    
    links = _load("affiliate_links", {})
    product_links = {k: v for k, v in links.items() if v["product_id"] == product_id}
    
    clicks = sum(l.get("clicks", 0) for l in product_links.values())
    conversions = sum(l.get("conversions", 0) for l in product_links.values())
    
    return jsonify({
        "product": PRODUCTS[product_id]["name"],
        "links": len(product_links),
        "clicks": clicks,
        "conversions": conversions,
        "conversion_rate": f"{(conversions/clicks*100):.1f}%" if clicks > 0 else "0%",
        "links_detail": product_links
    })

# ========== 管理面板 ==========
@app.route("/dashboard")
def dashboard():
    links = _load("affiliate_links", {})
    stats = _load("click_stats", {})
    
    total_clicks = sum(l.get("clicks", 0) for l in links.values())
    total_conversions = sum(l.get("conversions", 0) for l in links.values())
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>Agent Billing Gateway - Dashboard</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { font-family: -apple-system, sans-serif; background: #0f172a; color: #e2e8f0; padding: 20px; }
            h1 { color: #38bdf8; margin-bottom: 20px; }
            .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-bottom: 30px; }
            .card { background: #1e293b; border-radius: 12px; padding: 20px; }
            .card h3 { color: #94a3b8; font-size: 14px; margin-bottom: 8px; }
            .card .value { font-size: 28px; font-weight: bold; color: #38bdf8; }
            table { width: 100%; border-collapse: collapse; background: #1e293b; border-radius: 12px; overflow: hidden; }
            th, td { padding: 12px 16px; text-align: left; border-bottom: 1px solid #334155; }
            th { background: #334155; color: #94a3b8; font-size: 13px; }
            td { font-size: 14px; }
            .tag { display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 12px; }
            .tag-green { background: #166534; color: #4ade80; }
            .tag-blue { background: #1e3a5f; color: #38bdf8; }
            a { color: #38bdf8; text-decoration: none; }
            a:hover { text-decoration: underline; }
        </style>
    </head>
    <body>
        <h1>🤖 Agent Billing Gateway</h1>
        <div class="grid">
            <div class="card">
                <h3>产品总数</h3>
                <div class="value">{{ products_count }}</div>
            </div>
            <div class="card">
                <h3>追踪链接</h3>
                <div class="value">{{ links_count }}</div>
            </div>
            <div class="card">
                <h3>总点击</h3>
                <div class="value">{{ clicks_count }}</div>
            </div>
            <div class="card">
                <h3>总转化</h3>
                <div class="value">{{ conversions_count }}</div>
            </div>
        </div>
        <h2 style="margin-bottom:16px;color:#f1f5f9;">📦 产品目录</h2>
        <table>
            <tr>
                <th>产品</th>
                <th>分类</th>
                <th>月费</th>
                <th>佣金率</th>
                <th>链接</th>
            </tr>
            {% for pid, p in product_list.items() %}
            <tr>
                <td><a href="{{ p.url }}" target="_blank">{{ p.name }}</a></td>
                <td><span class="tag tag-blue">{{ p.category }}</span></td>
                <td>¥{{ p.price_monthly }}/月</td>
                <td><span class="tag tag-green">{{ (p.affiliate_rate * 100)|int }}%</span></td>
                <td><a href="/api/affiliate/{{ pid }}?ref=dashboard">生成链接</a></td>
            </tr>
            {% endfor %}
        </table>
    </body>
    </html>
    """
    return render_template_string(html, 
        products_count=len(PRODUCTS),
        links_count=len(links),
        clicks_count=total_clicks,
        conversions_count=total_conversions,
        product_list=PRODUCTS
    )

# ========== 健康检查 ==========
@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "service": "agent-billing-gateway", "time": datetime.now().isoformat()})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
