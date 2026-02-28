from selenium import webdriver
from selenium.webdriver.common.by import By
import pandas

driver = webdriver.Chrome()

my_url = "https://movie.douban.com/top250"
driver.get(my_url)

result_list = []
for i in range(0, 3):
    element_hds = driver.find_elements(By.CLASS_NAME, "hd")
    for element_hd in element_hds[0: 3]:
        data_dict = {
            "title": "",
            "rate": "",
            "short": ""
        }
        
        element_a = element_hd.find_element(By.TAG_NAME, "a")
        href = element_a.get_attribute("href")
        driver.execute_script("window.open('');")
        driver.switch_to.window(driver.window_handles[1])
        driver.get(href)
        
        title = driver.find_element(By.TAG_NAME, "h1").text
        data_dict["title"] = title
        short = driver.find_element(By.CLASS_NAME, "short").text
        data_dict["short"] = short
        rate = driver.find_element(By.CLASS_NAME, "rating_num").text
        data_dict["rate"] = rate
        result_list.append(data_dict)

        driver.close()
        
        driver.switch_to.window(driver.window_handles[0])
    
    element_next = driver.find_element(By.CLASS_NAME, "next")
    element_a_next = element_next.find_element(By.TAG_NAME, "a")
    element_a_next.click()

print(result_list)

excel = pandas.DataFrame(result_list)
excel.to_excel("豆瓣.xlsx", index = False)

driver.quit()

