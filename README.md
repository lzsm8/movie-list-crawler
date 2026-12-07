# Movie List Crawler

爬虫练习, 爬取TMDB电影榜单前一百的电影, 获取详情, 并保存在csv文件中

## 流程

```
网络请求--->网页解析--->数据提取--->数据清洗--->数据保存
```

## 配置

* `MOVIE_LIST_FILE` (存储数据的csv文件路径, 默认为csv_data/movie_list.csv)
* `TMDB_BASE_URL` (TMDB首页, https://www.themoviedb.org)
* `TMDB_TOP_URL_1` (TMDB电影列表第一页, https://www.themoviedb.org/movie/top-rated)
* `TMDB_TOP_URL_2` (TMDB电影列表第二页及以后, https://www.themoviedb.org/discover/movie/items)

