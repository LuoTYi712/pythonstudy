from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

# Create a presentation object
prs = Presentation()

# Define slide layout
slide_layout = prs.slide_layouts[0]  # Title Slide
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
subtitle = slide.placeholders[1]

# Title Slide
title.text = "计算器模拟程序"
subtitle.text = "面向对象程序设计课程设计\n王哲, 软件工程2303, 学号: 23408010316\n西安科技大学\n2024年6月28日"

# Slide 2: 项目简介
slide_layout = prs.slide_layouts[1]  # Title and Content
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
content = slide.placeholders[1]
title.text = "项目简介"
content.text = (
    "本项目旨在模拟和实践软件开发的基本流程。通过开发一个简单的计算器程序，展示从需求分析到实现的全过程。"
)

# Slide 3: 需求分析
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
content = slide.placeholders[1]
title.text = "需求分析"
content.text = (
    "功能需求:\n"
    "- 基本运算：加、减、乘、除。\n"
    "- 显示计算过程。\n"
    "- 保存计算过程和结果到文件。\n"
    "- 支持高级运算：平方根、幂运算。\n"
    "- 界面友好，操作简便。\n\n"
    "非功能需求:\n"
    "- 计算过程迅速，响应时间短。\n"
    "- 处理非法输入并给出提示。\n"
    "- 代码清晰，模块化设计，易于维护和扩展。"
)

# Slide 4: 系统架构
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
content = slide.placeholders[1]
title.text = "系统架构"
content.text = (
    "分层架构设计：\n"
    "- 用户界面层\n"
    "- 数据处理层\n"
    "- 数据保存层\n\n"
    "各层的主要职责"
)

# Slide 5: 主要模块
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
content = slide.placeholders[1]
title.text = "主要模块"
content.text = (
    "主界面模块:\n"
    "- 显示用户输入和计算结果\n"
    "- 显示计算过程的文本区域\n"
    "- 各类运算按钮和功能按钮\n\n"
    "计算逻辑模块:\n"
    "- 实现基本运算和高级运算功能\n"
    "- 处理用户输入，更新显示结果和历史记录\n\n"
    "文件操作模块:\n"
    "- 将计算过程和结果保存到文件中，并记录当前时间"
)

# Slide 6: 类设计
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
content = slide.placeholders[1]
title.text = "类设计"
content.text = (
    "Calculator类:\n"
    "- 负责用户界面和事件处理逻辑\n"
    "- 主要成员变量：JTextField, JTextArea, StringBuilder, double, boolean\n\n"
    "FileManager类:\n"
    "- 负责文件操作\n"
    "- 方法：saveToFile()"
)

# Slide 7: 用户界面设计
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
content = slide.placeholders[1]
title.text = "用户界面设计"
content.text = (
    "窗口布局：\n"
    "- 北部：显示用户输入和计算结果的文本框\n"
    "- 中部：运算按钮和功能按钮的面板\n"
    "- 南部：显示计算过程的文本区域\n\n"
    "按钮布局：\n"
    "- 使用GridLayout布局，分为6行4列"
)

# Slide 8: 计算逻辑实现
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
content = slide.placeholders[1]
title.text = "计算逻辑实现"
content.text = (
    "根据操作符进行相应的数学计算\n"
    "- 处理特殊情况，如除以0\n"
    "- 实现高级运算功能：平方根、幂运算"
)

# Slide 9: 测试用例
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
content = slide.placeholders[1]
title.text = "测试用例"
content.text = (
    "功能测试：加法、减法、乘法、除法、平方根、幂运算\n"
    "- 错误处理测试：除以0的情况\n"
    "- 文件保存测试：验证保存功能，包括时间记录"
)

# Slide 10: 系统测试报告
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
content = slide.placeholders[1]
title.text = "系统测试报告"
content.text = (
    "每个测试用例的预期结果和实际结果\n"
    "- 测试状态（通过/失败）\n"
    "- 示例测试报告的截图或描述"
)

# Slide 11: 总结
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
content = slide.placeholders[1]
title.text = "总结"
content.text = (
    "通过本实验，掌握了Java语言的基本编程技巧\n"
    "- 了解了面向对象程序设计的基本思想和方法\n"
    "- 系统测试确保了程序的功能正确性和界面友好性\n"
    "- 识别了一些不足之处，为未来改进提供了方向"
)

# Slide 12: 参考文献
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
content = slide.placeholders[1]
title.text = "参考文献"
content.text = (
    "1. 刘玉龙, 朱文松. Java Native Interface技术研究、设计与实践[J]. 数字通信世界, 2024-04-20.\n"
    "2. 肖波, 陈正学. 基于JAVA的描述语言应用[J]. 电脑学习, 2009-04-01.\n"
    "3. 马庆. 计算机软件开发中JAVA编程语言的应用[J]. 山西电子技术, 2023-12-15.\n"
    "4. 张立明, 李云. Java面向对象程序设计案例教程[M]. 北京: 高等教育出版社, 2021.\n"
    "5. 薛文骞. Java编程中异常处理的方法和技巧研究[J]. 无线互联科技, 2023-09-10.\n"
    "6. 陈国君, 陈磊, 李梅生, 刘洋, 鲜征征, 刘秋莲. Java程序设计基础（第6版）[M]. 北京: 清华大学出版社, 2019."
)

# Slide 13: 问答
slide_layout = prs.slide_layouts[1]  # Title and Content
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
content = slide.placeholders[1]
title.text = "问答"
content.text = "欢迎提出问题\n提供进一步的讨论和解答"

# Save the presentation
pptx_file = "/mnt/data/计算器模拟程序讲解.pptx"
prs.save(pptx_file)

pptx_file
