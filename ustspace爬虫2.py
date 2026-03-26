from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
import pandas


def normalize_key(raw_key):
    return " ".join(raw_key.replace("\n", " ").split()).lower()


def normalize_text(raw_text):
    return " ".join(raw_text.split())


def parse_course_details(course_block):
    course_info = course_block.find_element(By.CSS_SELECTOR, ".courseinfo")
    title_text = course_info.find_element(By.CLASS_NAME, "subject").text.strip()

    row_data = {
        "course": title_text,
        "matching": "",
    }

    matching_nodes = course_info.find_elements(By.CLASS_NAME, "matching")
    if matching_nodes:
        row_data["matching"] = matching_nodes[0].text.strip()

    details_table_rows = course_info.find_elements(By.CSS_SELECTOR, ".popupdetail table > tbody > tr")
    for detail_row in details_table_rows:
        th_nodes = detail_row.find_elements(By.TAG_NAME, "th")
        td_nodes = detail_row.find_elements(By.TAG_NAME, "td")
        if not th_nodes or not td_nodes:
            continue

        detail_key = normalize_key(th_nodes[0].text)
        detail_val = normalize_text(td_nodes[0].text)
        row_data[detail_key] = detail_val

    return row_data


def parse_sections(course_block, course_title):
    section_rows = []
    main_rows = course_block.find_elements(By.CSS_SELECTOR, "table.sections tr.mainRow")
    for main_row in main_rows:
        tds = main_row.find_elements(By.TAG_NAME, "td")
        if len(tds) < 10:
            continue

        section_data = {
            "course": course_title,
            "section": tds[0].text.strip(),
            "date_time": tds[1].text.strip(),
            "room": tds[2].text.strip(),
            "instructor": " ".join(a.text.strip() for a in tds[3].find_elements(By.TAG_NAME, "a") if a.text.strip()),
            "ta_ia_gta": " | ".join(a.text.strip() for a in tds[4].find_elements(By.TAG_NAME, "a") if a.text.strip()),
            "quota": tds[5].text.strip(),
            "enrol": tds[6].text.strip(),
            "avail": tds[7].text.strip(),
            "wait": tds[8].text.strip(),
            "remarks": tds[9].text.strip(),
        }
        section_rows.append(section_data)

    return section_rows


driver = webdriver.Chrome()

my_url = "https://w5.ab.ust.hk/wcq/cgi-bin/2510/"
driver.get(my_url)

course_result_list = []
section_result_list = []

element_id = driver.find_element(By.ID, "subjectItems")
element_subjects = element_id.find_elements(By.TAG_NAME, "a")
subject_links = [subject.get_attribute("href") for subject in element_subjects]

for href_a in subject_links:
    driver.execute_script("window.open('');")
    driver.switch_to.window(driver.window_handles[1])
    driver.get(href_a)

    course_blocks = driver.find_elements(By.CSS_SELECTOR, "div.course")
    for course_block in course_blocks:
        try:
            course_info = course_block.find_element(By.CSS_SELECTOR, ".courseinfo")
            # 如果详情未展开，先展开，确保可拿到完整文本。
            courseattr_nodes = course_info.find_elements(By.CLASS_NAME, "courseattr")
            if courseattr_nodes and "active" not in courseattr_nodes[0].get_attribute("class"):
                icon = course_info.find_element(By.CLASS_NAME, "iconContainer")
                icon.click()

            course_data = parse_course_details(course_block)
            course_result_list.append(course_data)

            sections = parse_sections(course_block, course_data["course"])
            section_result_list.extend(sections)
        except NoSuchElementException:
            continue

    driver.close()
    driver.switch_to.window(driver.window_handles[0])

print("course rows:", len(course_result_list))
print("section rows:", len(section_result_list))

pandas.DataFrame(course_result_list).to_excel("ustspace_courses.xlsx", index=False)
pandas.DataFrame(section_result_list).to_excel("ustspace_sections.xlsx", index=False)

driver.quit()
