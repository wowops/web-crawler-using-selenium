from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
import pandas

driver = webdriver.Chrome()

my_url = "https://w5.ab.ust.hk/wcq/cgi-bin/2410/"
driver.get(my_url)
# 点开网址

result_list = []

element_id = driver.find_element(By.ID, "subjectItems")
element_subjects = element_id.find_elements(By.TAG_NAME, "a")
for subject in element_subjects:
    href_a = subject.get_attribute("href")
    driver.execute_script("window.open('');")
    driver.switch_to.window(driver.window_handles[1])
    driver.get(href_a)
    # 点开course大类
    element_extras = driver.find_elements(By.CLASS_NAME, "courseinfo")
    for extra in element_extras:
        data_dict = {
        "course": "",
        "pre-requisite": "",
        "co-requisite": "",
        }
        course = extra.find_element(By.CLASS_NAME, "subject").text
        data_dict["course"] = course
        # 课程名
        icon = extra.find_element(By.CLASS_NAME, "downIcon")
        icon.click()
        # 展开信息
        try:
            pre_requisite_xpath = "//th[text()='PRE-REQUISITE']/following-sibling::td"
            pre_requisite = driver.find_element(By.XPATH, pre_requisite_xpath).text
        # 使用XPath查找包含"PRE-REQUISITE"文本的<th>元素
        # 并使用following-sibling:: 轴来定位紧随其后的<td>元素
            data_dict["pre-requisite"] = pre_requisite
        except NoSuchElementException:
            pass
        # 如果没有找到相应的<th>元素，则执行pass操作
        try:
            co_requisite_xpath = "//th[text()='CO-REQUISITE']/following-sibling::td"
            co_requisite = driver.find_element(By.XPATH, co_requisite_xpath).text
            data_dict["co-requisite"] = co_requisite
        except NoSuchElementException:
            pass

        result_list.append(data_dict)
    
    driver.close()
    driver.switch_to.window(driver.window_handles[0])
    # 回到上一页
        
print(result_list)
# 终端输出
excel = pandas.DataFrame(result_list)
excel.to_excel("ustspace.xlsx", index = False)
# 做成excel表格
driver.quit()
