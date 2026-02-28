from selenium import webdriver
from selenium.webdriver.common.by import By
import pandas

driver = webdriver.Chrome()

my_url = "https://prog-crs.hkust.edu.hk/ugcourse/2024-25"
driver.get(my_url)
# 点开网址

result_list = []

element_hds = driver.find_elements(By.CLASS_NAME, "subject")
for element_hd in element_hds:
    element_a = element_hd.find_element(By.TAG_NAME, "a")
    href_a = element_a.get_attribute("href")
    driver.execute_script("window.open('');")
    driver.switch_to.window(driver.window_handles[1])
    driver.get(href_a)
    # 点进course

    element = driver.find_element(By.CSS_SELECTOR, 'a.btn#expand-all-course')
    element.click()
    # 点开expand all

    items = driver.find_elements(By.CLASS_NAME, "accordion-item")
    for item in items:
        data_dict = {
        "code": "",
        "title": "",
        "unit": "",
        "description": ""
        }
        
        code = item.find_element(By.CLASS_NAME, "crse-code").text
        data_dict["code"] = code
        title = item.find_element(By.CLASS_NAME, "crse-title").text
        data_dict["title"] = title
        unit = item.find_element(By.CLASS_NAME, "crse-unit").text
        data_dict["unit"] = unit
        description = item.find_elements(By.CLASS_NAME, "data")
        data_dict["description"] = description[-1].text
        
        result_list.append(data_dict)
    # 获取数据
    
    driver.close()
    driver.switch_to.window(driver.window_handles[0])
    # 回到上一页

print(result_list)
# 终端输出

excel = pandas.DataFrame(result_list)
excel.to_excel("ugcourse.xlsx", index = False)
# 做成excel表格

driver.quit()