from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from datetime import datetime
import os

# 创建一个演示文稿对象
prs = Presentation()

# 幻灯片 1：标题幻灯片
slide_layout = prs.slide_layouts[0]  # 标题幻灯片布局
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
subtitle = slide.placeholders[1]

title.text = "洛天依介绍"
subtitle.text = "时间轴介绍，支持和争议"

# 幻灯片 2：洛天依简介
slide_layout = prs.slide_layouts[1]  # 标题和内容布局
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
content = slide.placeholders[1]
title.text = "洛天依简介"
content.text = (
    "洛天依（Luo Tianyi）是中国第一个虚拟歌手，于2012年由上海禾念信息科技有限公司与YAMAHA合作推出。"
    "她的形象设计基于中文Vocaloid引擎，能用中文和日文演唱。洛天依的声优是中国歌手山新。"
)

# 幻灯片 3：时间轴
slide_layout = prs.slide_layouts[1]  # 标题和内容布局
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
content = slide.placeholders[1]
title.text = "洛天依发展时间轴"
content.text = (
    "2012年：洛天依首次亮相\n"
    "2013年：发布首张专辑《洛天依 生日特别企划》\n"
    "2015年：洛天依3周年演唱会\n"
    "2017年：洛天依首次登上央视春晚\n"
    "2019年：发布最新专辑《洛天依2019生日特别企划》\n"
    "2021年：洛天依迎来9周年纪念"
)

# 幻灯片 4：支持和争议
slide_layout = prs.slide_layouts[1]  # 标题和内容布局
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
content = slide.placeholders[1]
title.text = "支持和争议"
content.text = (
    "支持：\n"
    "- 洛天依受到了许多粉丝的喜爱，尤其是在二次元文化圈子内。\n"
    "- 她的音乐作品质量高，覆盖了多种风格。\n"
    "- 洛天依的商业价值不断提升，合作品牌和代言逐年增加。\n\n"
    "争议：\n"
    "- 有人质疑虚拟偶像的商业模式，认为其不可持续。\n"
    "- 洛天依的虚拟形象有时被用作商业工具，引发部分粉丝的不满。"
)

# 幻灯片 5：图片展示
slide_layout = prs.slide_layouts[5]  # 标题幻灯片布局
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
title.text = "洛天依图片展示"

# 添加图片
img_path = 'D:\\82503\\壁纸图片\\1712930327826.jpg'  # 修改为实际的图片路径
left = Inches(1)
top = Inches(2)
height = Inches(3)
slide.shapes.add_picture(img_path, left, top, height=height)

# 获取用户文档目录
save_dir = os.path.join(os.path.expanduser("~"), "Documents")
os.makedirs(save_dir, exist_ok=True)
pptx_file = os.path.join(save_dir, "洛天依介绍.pptx")

# 保存演示文稿
prs.save(pptx_file)
print(f"PPT文件已生成: {pptx_file}")
