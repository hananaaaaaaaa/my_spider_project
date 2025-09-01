import requests
import sqlite3
import os
from datetime import datetime

class BaiduHotSearch:
    def __init__(self):
        self.url = "https://top.baidu.com/board?tab=realtime"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        self.db_file = "hotsearch.db"
        self.setup_database()
        
    def setup_database(self):
        """设置SQLite数据库"""
        try:
            self.conn = sqlite3.connect(self.db_file)
            self.cursor = self.conn.cursor()
            
            # 创建表
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS baidu_hotsearch (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    rank INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL,
                    heat TEXT,
                    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            self.conn.commit()
            print("✅ SQLite数据库设置成功!")
        except Exception as e:
            print(f"❌ 数据库设置失败: {e}")
            
    def fetch_simple_data(self):
        """获取测试数据"""
        print("📝 生成测试数据...")
        
        test_data = []
        topics = [
            "Python编程学习", "人工智能发展", "机器学习入门", 
            "深度学习实战", "数据分析技巧", "网络爬虫教程",
            "前端开发基础", "后端开发进阶", "数据库管理", "云计算技术"
        ]
        
        for i in range(1, 11):
            test_data.append({
                'rank': i,
                'title': f'{topics[i-1]} - 第{i}名热搜',
                'url': f'https://www.baidu.com/s?wd={topics[i-1]}',
                'heat': f'{i * 50}万'
            })
        
        print("生成的测试数据:")
        for item in test_data:
            print(f"{item['rank']:2d}. {item['title']} - 热度: {item['heat']}")
            
        return test_data
            
    def save_to_db(self, data):
        """保存数据到数据库"""
        try:
            for item in data:
                self.cursor.execute('''
                    INSERT INTO baidu_hotsearch (rank, title, url, heat)
                    VALUES (?, ?, ?, ?)
                ''', (item['rank'], item['title'], item['url'], item['heat']))
            
            self.conn.commit()
            print(f"✅ 成功保存 {len(data)} 条数据到数据库")
            return True
        except Exception as e:
            print(f"❌ 保存数据失败: {e}")
            return False
            
    def show_database_data(self):
        """显示数据库中的数据"""
        try:
            self.cursor.execute("SELECT * FROM baidu_hotsearch ORDER BY create_time DESC, rank ASC LIMIT 10")
            rows = self.cursor.fetchall()
            
            print("\n📊 数据库中的数据（最新10条）:")
            print("=" * 80)
            for row in rows:
                print(f"ID: {row[0]}, 排名: {row[1]}, 热度: {row[4]}")
                print(f"标题: {row[2]}")
                print(f"链接: {row[3]}")
                print(f"时间: {row[5]}")
                print("-" * 80)
        except Exception as e:
            print(f"❌ 查询数据失败: {e}")
            
    def run(self):
        """运行爬虫"""
        print("=" * 50)
        print("🐼 百度热搜爬虫开始运行 (SQLite版本)...")
        print("=" * 50)
        
        # 测试网络连接
        try:
            response = requests.get("https://www.baidu.com", timeout=5)
            print("✅ 网络连接测试成功!")
        except Exception as e:
            print(f"❌ 网络连接测试失败: {e}")
            print("请检查网络连接")
            return
        
        # 获取数据
        hot_data = self.fetch_simple_data()
        
        if hot_data:
            print("\n💾 正在保存到数据库...")
            if self.save_to_db(hot_data):
                print("🎉 数据保存成功!")
                
                # 显示数据库中的数据
                self.show_database_data()
            else:
                print("❌ 数据保存失败!")
        else:
            print("❌ 未获取到数据")
            
        # 关闭数据库连接
        self.conn.close()
        print("🔌 数据库连接已关闭")
        print(f"💾 数据库文件位置: {os.path.abspath(self.db_file)}")

if __name__ == "__main__":
    spider = BaiduHotSearch()
    spider.run()
