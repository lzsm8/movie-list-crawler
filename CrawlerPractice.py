# 爬取TMDB网站的电影榜单数据, 保存在csv中
# 电影名, 年份, 上映时间, 类型, 时长, 评分, 语言, 导演, 作者, 主演, slogan, 简介

import requests # 网络请求
import csv # csv文件
from lxml import html # 解析网页
import re

# 常量
MOVIE_LIST_FILE = "csv_data/movie_list.csv"
TMDB_BASE_URL = "https://www.themoviedb.org"
TMDB_TOP_URL_1 = "https://www.themoviedb.org/movie/top-rated"
TMDB_TOP_URL_2 = "https://www.themoviedb.org/discover/movie/items"


def get_year(y):
    year = y[0].strip() if y else ''
    year = year.replace('(', '').replace(')', '')
    return year

def get_date(d):
    release_date = d[0].strip() if d else ''
    date_res = re.search(r"\d{4}-\d{2}-\d{2}", release_date)
    date = date_res.group() if date_res else ''
    return date

def get_runtime(t):
    time = t[0].strip() if t else ''
    h_res = re.search(r"(\d+)h", time)
    m_res = re.search(r"(\d+)m", time)
    runtime_h = int(h_res.group(1)) if h_res else 0
    runtime_m = int(m_res.group(1)) if m_res else 0
    runtime = runtime_h * 60 + runtime_m
    return runtime

def get_movie_info(url):
    print(f"发送请求{url}, 获取电影详情...")
    response = requests.get(url, params={"language": "zh-CN"}, timeout=60)
    document = html.fromstring(response.content, parser=html.HTMLParser(encoding="utf-8"),)
    name = document.xpath("//*[@id='original_header']/div[2]/section/div[1]/h2/a/text()")
    year = document.xpath("//*[@id='original_header']/div[2]/section/div[1]/h2/span/text()")
    date = document.xpath("//*[@id='original_header']/div[2]/section/div[1]/div/span[@class='release']/text()")
    genre = document.xpath("//*[@id='original_header']/div[2]/section/div[1]/div/span[@class='genres']/a/text()")
    runtime = document.xpath("//*[@id='original_header']/div[2]/section/div[1]/div/span[@class='runtime']/text()")
    score = document.xpath("//*[@id='consensus_pill']/div/div[1]/div/div/@data-percent")
    lang = document.xpath("//*[@id='media_v4']/div/div/div[2]/div/section/div[1]/div/section[1]/p[3]/text()")
    director = document.xpath("//*[@id='featured_crew']/li[1]/p[1]/a/text()")
    author = document.xpath("//*[@id='featured_crew']/li[2]/p[1]/a/text()")
    actor = document.xpath("//*[@id='cast_scroller']/ol/li[1]/p[1]/a/text()")
    slogan = document.xpath("//*[@id='original_header']/div[2]/section/div[3]/h3[@class='tagline']/text()")
    intro = document.xpath("//*[@id='original_header']/div[2]/section/div[3]/div[1]/p/text()")

    movie_info = {
        "电影名": name[0].strip() if name else '',
        "年份": get_year(year),
        "上映时间": get_date(date),
        "类型": ",".join(genre) if genre else '',
        "时长": get_runtime(runtime),
        "评分": score[0].strip() if score else '',
        "语言": lang[0].strip() if lang else '',
        "导演": ",".join(director) if director else '',
        "作者": ",".join(author) if author else '',
        "主演": actor[0].strip() if actor else '',
        "宣传语": slogan[0].strip() if slogan else '',
        "简介": intro[0].strip() if intro else ''
    }

    return movie_info



def save_movie_info(movies):
    print(f"保存电影详情到csv文件...")
    with open(MOVIE_LIST_FILE, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames = ["电影名", "年份", "上映时间", "类型", "时长", "评分", "语言", "导演", "作者", "主演", "宣传语", "简介"])
        writer.writeheader()
        writer.writerows(movies)



def main():
    all_movies = []

    for page_num in range(1, 6):
        # 1. 发送请求
        if (page_num == 1):
            print(f"发送请求, 第{page_num}页, 获取电影列表...")
            response = requests.get(TMDB_TOP_URL_1, params={"language": "zh-CN"}, timeout=60)
        else:
            print(f"发送请求, 第{page_num}页, 获取电影列表...")
            response = requests.post(TMDB_TOP_URL_2,
                                     f"air_date.gte=&air_date.lte=&certification=&certification_country=US&debug=&first_air_date.gte=&first_air_date.lte=&include_adult=false&include_softcore=false&latest_ceremony.gte=&latest_ceremony.lte=&page={page_num}&primary_release_date.gte=&primary_release_date.lte=&region=&release_date.gte=&release_date.lte=2027-06-06&show_me=everything&sort_by=vote_average.desc&vote_average.gte=0&vote_average.lte=10&vote_count.gte=300&vote_count.lte=&watch_region=US&with_genres=&with_keywords=&with_networks=&with_origin_country=&with_original_language=&with_watch_monetization_types=&with_watch_providers=&with_release_type=&with_runtime.gte=0&with_runtime.lte=400&view=&discover_preset=top-rated",
                                     params={"language": "zh-CN"}, timeout=60)

        # 2. 解析数据
        document = html.fromstring(response.content, parser=html.HTMLParser(encoding="utf-8"), )
        movie_list = document.xpath("//div[@id='media-list']/div/div/div/div")

        # 3. 遍历列表获取电影详情
        for movie in movie_list:
            movie_url = movie.xpath(".//a/@href")
            if not movie_url:
                continue
            movie_url = TMDB_BASE_URL + movie_url[0]
            all_movies.append(get_movie_info(movie_url))

    # 4. 保存到csv
    save_movie_info(all_movies)




if __name__ == '__main__':
    main()