import os
import time
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager

# 创建保存图片的文件夹（并打印路径）
save_dir = "luotianyi_images"
os.makedirs(save_dir, exist_ok=True)  # exist_ok=True 避免文件夹已存在时报错
print(f"图片将保存到: {os.path.abspath(save_dir)}")

# Selenium 配置，修改为 Edge 相关配置
options = webdriver.EdgeOptions()
options.add_argument("--headless")
driver = webdriver.Edge(service=Service(EdgeChromiumDriverManager().install()), options=options)

# 访问百度图片
driver.get("https://image.baidu.com/search/index?tn=baiduimage&word=洛天依")
time.sleep(3)

# 滚动加载
for _ in range(3):
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)

# 解析图片
soup = BeautifulSoup(driver.page_source, "html.parser")
img_elements = soup.find_all("img", class_="main-img")  # 可能需要根据实际类名调整

# 下载图片
headers = {"User-Agent": "Mozilla/5.0"}
for idx, img in enumerate(img_elements[:10]):
    img_url = img.get("data-imgurl") or img.get("src")
    if img_url:
        try:
            response = requests.get(img_url, headers=headers, stream=True, timeout=5)
            with open(f"{save_dir}/luotianyi_{idx}.jpg", "wb") as f:
                f.write(response.content)
            print(f"下载成功: luotianyi_{idx}.jpg")
        except Exception as e:
            print(f"下载失败: {img_url}, 错误: {e}")

driver.quit()
print("爬取完成！")