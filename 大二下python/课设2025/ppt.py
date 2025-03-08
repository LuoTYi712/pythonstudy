from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

# 创建PPT文件
prs = Presentation()

# 幻灯片1：项目概述
slide1 = prs.slides.add_slide(prs.slide_layouts[0])  # 标题幻灯片
title = slide1.shapes.title
subtitle = slide1.placeholders[1]

title.text = "飞机订票系统项目进展汇报"
subtitle.text = "—— 核心功能模块开发完成"

# 幻灯片2：功能1 - 客户资料管理录入
slide2 = prs.slides.add_slide(prs.slide_layouts[1])  # 标题和内容
title = slide2.shapes.title
title.text = "功能1 - 客户资料管理录入"

content = slide2.placeholders[1]
tf = content.text_frame
tf.clear()

p = tf.add_paragraph()
p.text = "功能描述：录入航班基本信息，包括航班号、起降城市、时间、票价等"
p.font.size = Pt(18)

p = tf.add_paragraph()
p.text = "技术实现：Python文件操作，JSON数据存储"
p.font.size = Pt(18)

p = tf.add_paragraph()
p.text = "演示："
p.font.size = Pt(18)
p = tf.add_paragraph()
p.text = "1. 运行截图（此处可替换为实际图片）"
p.font.size = Pt(16)
p = tf.add_paragraph()
p.text = "2. 录入流程：输入航班号→起降城市→时间→票价→座位数"
p.font.size = Pt(16)

# 插入图片占位符（需自行替换为实际截图）
left = Inches(1)
top = Inches(4)
width = Inches(8)
height = Inches(3)
# slide2.shapes.add_picture("flight_input.png", left, top, width=width, height=height)

# 幻灯片3：功能2 - 按航班号查询
slide3 = prs.slides.add_slide(prs.slide_layouts[1])
title = slide3.shapes.title
title.text = "功能2 - 按航班号查询航线情况"

content = slide3.placeholders[1]
tf = content.text_frame
tf.clear()

p = tf.add_paragraph()
p.text = "功能描述：通过航班号查询详细的航班信息"
p.font.size = Pt(18)

p = tf.add_paragraph()
p.text = "技术实现：JSON数据读取与展示"
p.font.size = Pt(18)

p = tf.add_paragraph()
p.text = "演示："
p.font.size = Pt(18)
p = tf.add_paragraph()
p.text = "查询结果示例："
p.font.size = Pt(16)
p = tf.add_paragraph()
p.text = "- 航班号/起降城市/时间"
p.font.size = Pt(16)
p = tf.add_paragraph()
p.text = "- 票价/折扣/剩余座位数"
p.font.size = Pt(16)
p = tf.add_paragraph()
p.text = "- 满仓状态：是/否"
p.font.size = Pt(16)

# 插入图片占位符
left = Inches(1)
top = Inches(4)
width = Inches(8)
height = Inches(3)
# slide3.shapes.add_picture("flight_query.png", left, top, width=width, height=height)

# 幻灯片4：功能3/4 - 订票与退票
slide4 = prs.slides.add_slide(prs.slide_layouts[1])
title = slide4.shapes.title
title.text = "功能3 - 订票功能 & 功能4 - 退票功能"

content = slide4.placeholders[1]
tf = content.text_frame
tf.clear()

# 订票功能
p = tf.add_paragraph()
p.text = "■ 订票功能描述："
p.font.bold = True
p.font.size = Pt(18)
p = tf.add_paragraph()
p.text = "查询可用航班→选择航班→输入乘客信息→完成预订"
p.font.size = Pt(16)

# 退票功能
p = tf.add_paragraph()
p.text = "\n■ 退票功能描述："
p.font.bold = True
p.font.size = Pt(18)
p = tf.add_paragraph()
p.text = "输入订单号→确认退票→更新航班座位→标记订单状态"
p.font.size = Pt(16)

# 技术实现
p = tf.add_paragraph()
p.text = "\n■ 技术实现："
p.font.bold = True
p.font.size = Pt(18)
p = tf.add_paragraph()
p.text = "1. 数据验证：输入格式检查、座位可用性校验"
p.font.size = Pt(16)
p = tf.add_paragraph()
p.text = "2. 事务处理：订单与航班数据一致性维护"
p.font.size = Pt(16)
p = tf.add_paragraph()
p.text = "3. 文件更新：JSON数据持久化存储"
p.font.size = Pt(16)

# 演示流程
p = tf.add_paragraph()
p.text = "\n■ 演示："
p.font.bold = True
p.font.size = Pt(18)
p = tf.add_paragraph()
p.text = "1. 订票流程截图（左） & 2. 退票流程截图（右）"
p.font.size = Pt(16)

# 插入图片占位符
left = Inches(1)
top = Inches(5)
width = Inches(3.5)
height = Inches(2)
# slide4.shapes.add_picture("book_ticket.png", left, top, width=width, height=height)
# slide4.shapes.add_picture("refund_ticket.png", left+Inches(4.5), top, width=width, height=height)

# 幻灯片5：项目总结与下一步计划
slide5 = prs.slides.add_slide(prs.slide_layouts[1])
title = slide5.shapes.title
title.text = "项目总结与下一步计划"

content = slide5.placeholders[1]
tf = content.text_frame
tf.clear()

# 已完成工作
p = tf.add_paragraph()
p.text = "■ 已完成工作："
p.font.bold = True
p.font.size = Pt(18)
p = tf.add_paragraph()
p.text = "1. 客户资料管理录入模块"
p.font.size = Pt(16)
p = tf.add_paragraph()
p.text = "2. 按航班号查询模块"
p.font.size = Pt(16)
p = tf.add_paragraph()
p.text = "3. 订票功能模块"
p.font.size = Pt(16)
p = tf.add_paragraph()
p.text = "4. 退票功能模块"
p.font.size = Pt(16)

# 遇到的挑战
p = tf.add_paragraph()
p.text = "\n■ 遇到的挑战："
p.font.bold = True
p.font.size = Pt(18)
p = tf.add_paragraph()
p.text = "1. 数据一致性维护：订单与航班座位同步更新"
p.font.size = Pt(16)
p = tf.add_paragraph()
p.text = "2. 用户输入验证：日期格式、数值范围等异常处理"
p.font.size = Pt(16)

# 下一步计划
p = tf.add_paragraph()
p.text = "\n■ 下一步计划："
p.font.bold = True
p.font.size = Pt(18)
p = tf.add_paragraph()
p.text = "1. 开发剩余功能模块（航线查询、数据备份等）"
p.font.size = Pt(16)
p = tf.add_paragraph()
p.text = "2. 系统集成测试，优化用户交互流程"
p.font.size = Pt(16)
p = tf.add_paragraph()
p.text = "3. 完善错误处理机制，提升系统稳定性"
p.font.size = Pt(16)

# 保存PPT
prs.save("飞机订票系统项目进展汇报.pptx")
print("PPT生成完成！文件保存为'飞机订票系统项目进展汇报.pptx'")