"""车辆租赁管理系统 - 数据库模块"""

import pymysql
from pymysql.cursors import DictCursor
from typing import Optional, List, Dict
from datetime import datetime

# 尝试从配置文件导入数据库配置
try:
    from car_rental.db_config import DB_CONFIG
except ImportError:
    # 如果配置文件不存在，使用默认配置
    DB_CONFIG = {
        'host': 'localhost',
        'port': 3306,
        'user': 'root',
        'password': 'xmr155668.',
        'database': 'car_rental_db',
        'charset': 'utf8mb4'
    }


class Database:
    """数据库管理类"""

    def __init__(self,
                 host: str = None,
                 port: int = None,
                 user: str = None,
                 password: str = None,
                 database: str = None,
                 charset: str = None):
        """初始化数据库连接配置"""
        self.host = host or DB_CONFIG.get('host', 'localhost')
        self.port = port or DB_CONFIG.get('port', 3306)
        self.user = user or DB_CONFIG.get('user', 'root')
        self.password = password if password is not None else DB_CONFIG.get('password', 'xmr155668.')
        self.database = database or DB_CONFIG.get('database', 'car_rental_db')
        self.charset = charset or DB_CONFIG.get('charset', 'utf8mb4')

        # 初始化数据库和表
        self.init_database()

    def get_connection(self):
        """获取数据库连接"""
        try:
            conn = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                charset=self.charset,
                cursorclass=DictCursor,
                autocommit=False
            )
            return conn
        except pymysql.Error as e:
            print(f"数据库连接失败: {e}")
            raise

    def init_database(self):
        """初始化数据库和表"""
        try:
            # 首先连接到MySQL服务器（不指定数据库）
            conn = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                charset=self.charset
            )
            cursor = conn.cursor()

            # 创建数据库（如果不存在）
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS {self.database} CHARACTER SET {self.charset} COLLATE {self.charset}_unicode_ci")
            conn.commit()
            cursor.close()
            conn.close()

            # 连接到指定数据库
            conn = self.get_connection()
            cursor = conn.cursor()

            # 创建用户表
            cursor.execute("""
                           CREATE TABLE IF NOT EXISTS users
                           (
                               user_id
                               INT
                               AUTO_INCREMENT
                               PRIMARY
                               KEY,
                               username
                               VARCHAR
                           (
                               50
                           ) UNIQUE NOT NULL,
                               password VARCHAR
                           (
                               100
                           ) NOT NULL,
                               user_type ENUM
                           (
                               '客户',
                               '司机',
                               '管理员',
                               '系统管理员'
                           ) NOT NULL,
                               created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                               ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                           """)

            # 创建车辆信息表
            cursor.execute("""
                           CREATE TABLE IF NOT EXISTS vehicles
                           (
                               plate_number
                               VARCHAR
                           (
                               20
                           ) PRIMARY KEY,
                               vehicle_type VARCHAR
                           (
                               50
                           ) NOT NULL,
                               vehicle_name VARCHAR
                           (
                               100
                           ) NOT NULL,
                               price DECIMAL
                           (
                               10,
                               2
                           ),
                               purchase_date DATE,
                               vehicle_status ENUM
                           (
                               '可用',
                               '已租',
                               '维修中',
                               '已报废'
                           ) DEFAULT '可用',
                               rental_rate DECIMAL
                           (
                               10,
                               2
                           ) NOT NULL,
                               created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                               updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                               ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                           """)

            # 创建客户信息表
            cursor.execute("""
                           CREATE TABLE IF NOT EXISTS customers
                           (
                               id_card
                               VARCHAR
                           (
                               18
                           ) PRIMARY KEY,
                               name VARCHAR
                           (
                               50
                           ) NOT NULL,
                               gender ENUM
                           (
                               '男',
                               '女'
                           ) NOT NULL,
                               birth_date DATE,
                               address VARCHAR
                           (
                               200
                           ),
                               phone VARCHAR
                           (
                               20
                           ),
                               created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                               updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                               ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                           """)

            # 创建司机信息表
            cursor.execute("""
                           CREATE TABLE IF NOT EXISTS drivers
                           (
                               id_card
                               VARCHAR
                           (
                               18
                           ) PRIMARY KEY,
                               name VARCHAR
                           (
                               50
                           ) NOT NULL,
                               gender ENUM
                           (
                               '男',
                               '女'
                           ) NOT NULL,
                               birth_date DATE,
                               address VARCHAR
                           (
                               200
                           ),
                               phone VARCHAR
                           (
                               20
                           ),
                               license_number VARCHAR
                           (
                               50
                           ) UNIQUE NOT NULL,
                               created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                               updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                               ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                           """)

            # 创建租赁信息表
            cursor.execute("""
                           CREATE TABLE IF NOT EXISTS rentals
                           (
                               rental_id
                               INT
                               AUTO_INCREMENT
                               PRIMARY
                               KEY,
                               plate_number
                               VARCHAR
                           (
                               20
                           ) NOT NULL,
                               customer_id_card VARCHAR
                           (
                               18
                           ) NOT NULL,
                               driver_id_card VARCHAR
                           (
                               18
                           ),
                               rental_mode ENUM
                           (
                               '自驾',
                               '代驾'
                           ) NOT NULL,
                               rental_rate DECIMAL
                           (
                               10,
                               2
                           ) NOT NULL,
                               rental_period INT NOT NULL COMMENT '租赁期限（天）',
                               deposit DECIMAL
                           (
                               10,
                               2
                           ) NOT NULL,
                               start_date DATE NOT NULL,
                               return_date DATE,
                               actual_amount DECIMAL
                           (
                               10,
                               2
                           ),
                               status ENUM
                           (
                               '进行中',
                               '已完成',
                               '已取消'
                           ) DEFAULT '进行中',
                               created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                               updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                               FOREIGN KEY
                           (
                               plate_number
                           ) REFERENCES vehicles
                           (
                               plate_number
                           ),
                               FOREIGN KEY
                           (
                               customer_id_card
                           ) REFERENCES customers
                           (
                               id_card
                           ),
                               FOREIGN KEY
                           (
                               driver_id_card
                           ) REFERENCES drivers
                           (
                               id_card
                           )
                               ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                           """)

            # 创建默认系统管理员
            cursor.execute("""
                           INSERT
                           IGNORE INTO users (username, password, user_type) 
                VALUES ('admin', 'admin123', '系统管理员')
                           """)

            conn.commit()
            cursor.close()
            conn.close()

        except pymysql.Error as e:
            print(f"数据库初始化失败: {e}")
            raise

    # ========== 用户相关方法 ==========

    def verify_user(self, username: str, password: str) -> Optional[Dict]:
        """验证用户登录"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM users WHERE username = %s AND password = %s",
                (username, password)
            )
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            return dict(result) if result else None
        except Exception as e:
            print(f"验证用户失败: {e}")
            return None

    def add_user(self, username: str, password: str, user_type: str) -> bool:
        """添加用户"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, password, user_type) VALUES (%s, %s, %s)",
                (username, password, user_type)
            )
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except pymysql.IntegrityError:
            return False
        except Exception as e:
            print(f"添加用户失败: {e}")
            return False

    def get_all_users(self) -> List[Dict]:
        """获取所有用户"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users ORDER BY user_id")
            rows = cursor.fetchall()
            cursor.close()
            conn.close()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"获取用户列表失败: {e}")
            return []

    def update_user(self, user_id: int, username: str = None, password: str = None, user_type: str = None) -> bool:
        """更新用户信息"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            updates = []
            params = []

            if username is not None:
                updates.append("username = %s")
                params.append(username)
            if password is not None:
                updates.append("password = %s")
                params.append(password)
            if user_type is not None:
                updates.append("user_type = %s")
                params.append(user_type)

            if not updates:
                cursor.close()
                conn.close()
                return False

            params.append(user_id)
            sql = f"UPDATE users SET {', '.join(updates)} WHERE user_id = %s"
            cursor.execute(sql, params)
            conn.commit()
            success = cursor.rowcount > 0
            cursor.close()
            conn.close()
            return success
        except Exception as e:
            print(f"更新用户失败: {e}")
            return False

    def delete_user(self, user_id: int) -> bool:
        """删除用户"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
            conn.commit()
            success = cursor.rowcount > 0
            cursor.close()
            conn.close()
            return success
        except Exception as e:
            print(f"删除用户失败: {e}")
            return False

    # ========== 车辆信息相关方法 ==========

    def add_vehicle(self, plate_number: str, vehicle_type: str, vehicle_name: str,
                    price: Optional[float] = None, purchase_date: Optional[str] = None,
                    vehicle_status: str = '可用', rental_rate: float = 0) -> bool:
        """添加车辆"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                           INSERT INTO vehicles (plate_number, vehicle_type, vehicle_name, price,
                                                 purchase_date, vehicle_status, rental_rate)
                           VALUES (%s, %s, %s, %s, %s, %s, %s)
                           """, (plate_number, vehicle_type, vehicle_name, price, purchase_date, vehicle_status,
                                 rental_rate))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except pymysql.IntegrityError:
            return False
        except Exception as e:
            print(f"添加车辆失败: {e}")
            return False

    def get_vehicle(self, plate_number: str) -> Optional[Dict]:
        """获取车辆信息"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM vehicles WHERE plate_number = %s", (plate_number,))
            row = cursor.fetchone()
            cursor.close()
            conn.close()
            return dict(row) if row else None
        except Exception as e:
            print(f"获取车辆失败: {e}")
            return None

    def search_vehicles(self, keyword: str = "", status: str = None) -> List[Dict]:
        """搜索车辆"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            if keyword and status:
                cursor.execute("""
                               SELECT *
                               FROM vehicles
                               WHERE (plate_number LIKE %s OR vehicle_name LIKE %s OR vehicle_type LIKE %s)
                                 AND vehicle_status = %s
                               ORDER BY plate_number
                               """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%", status))
            elif keyword:
                cursor.execute("""
                               SELECT *
                               FROM vehicles
                               WHERE plate_number LIKE %s
                                  OR vehicle_name LIKE %s
                                  OR vehicle_type LIKE %s
                               ORDER BY plate_number
                               """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))
            elif status:
                cursor.execute("SELECT * FROM vehicles WHERE vehicle_status = %s ORDER BY plate_number", (status,))
            else:
                cursor.execute("SELECT * FROM vehicles ORDER BY plate_number")

            rows = cursor.fetchall()
            cursor.close()
            conn.close()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"搜索车辆失败: {e}")
            return []

    def update_vehicle(self, plate_number: str, **kwargs) -> bool:
        """更新车辆信息"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            updates = []
            params = []

            allowed_fields = ['vehicle_type', 'vehicle_name', 'price', 'purchase_date',
                              'vehicle_status', 'rental_rate']

            for field, value in kwargs.items():
                if field in allowed_fields and value is not None:
                    updates.append(f"{field} = %s")
                    params.append(value)

            if not updates:
                cursor.close()
                conn.close()
                return False

            params.append(plate_number)
            sql = f"UPDATE vehicles SET {', '.join(updates)} WHERE plate_number = %s"
            cursor.execute(sql, params)
            conn.commit()
            success = cursor.rowcount > 0
            cursor.close()
            conn.close()
            return success
        except Exception as e:
            print(f"更新车辆失败: {e}")
            return False

    def delete_vehicle(self, plate_number: str) -> bool:
        """删除车辆"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM vehicles WHERE plate_number = %s", (plate_number,))
            conn.commit()
            success = cursor.rowcount > 0
            cursor.close()
            conn.close()
            return success
        except Exception as e:
            print(f"删除车辆失败: {e}")
            return False

    # ========== 客户信息相关方法 ==========

    def add_customer(self, id_card: str, name: str, gender: str,
                     birth_date: Optional[str] = None, address: str = "", phone: str = "") -> bool:
        """添加客户"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                           INSERT INTO customers (id_card, name, gender, birth_date, address, phone)
                           VALUES (%s, %s, %s, %s, %s, %s)
                           """, (id_card, name, gender, birth_date, address, phone))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except pymysql.IntegrityError:
            return False
        except Exception as e:
            print(f"添加客户失败: {e}")
            return False

    def get_customer(self, id_card: str) -> Optional[Dict]:
        """获取客户信息"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM customers WHERE id_card = %s", (id_card,))
            row = cursor.fetchone()
            cursor.close()
            conn.close()
            return dict(row) if row else None
        except Exception as e:
            print(f"获取客户失败: {e}")
            return None

    def search_customers(self, keyword: str = "") -> List[Dict]:
        """搜索客户"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            if keyword:
                cursor.execute("""
                               SELECT *
                               FROM customers
                               WHERE id_card LIKE %s
                                  OR name LIKE %s
                                  OR phone LIKE %s
                               ORDER BY name
                               """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))
            else:
                cursor.execute("SELECT * FROM customers ORDER BY name")

            rows = cursor.fetchall()
            cursor.close()
            conn.close()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"搜索客户失败: {e}")
            return []

    def update_customer(self, id_card: str, **kwargs) -> bool:
        """更新客户信息"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            updates = []
            params = []

            allowed_fields = ['name', 'gender', 'birth_date', 'address', 'phone']

            for field, value in kwargs.items():
                if field in allowed_fields and value is not None:
                    updates.append(f"{field} = %s")
                    params.append(value)

            if not updates:
                cursor.close()
                conn.close()
                return False

            params.append(id_card)
            sql = f"UPDATE customers SET {', '.join(updates)} WHERE id_card = %s"
            cursor.execute(sql, params)
            conn.commit()
            success = cursor.rowcount > 0
            cursor.close()
            conn.close()
            return success
        except Exception as e:
            print(f"更新客户失败: {e}")
            return False

    # ========== 司机信息相关方法 ==========

    def add_driver(self, id_card: str, name: str, gender: str, license_number: str,
                   birth_date: Optional[str] = None, address: str = "", phone: str = "") -> bool:
        """添加司机"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                           INSERT INTO drivers (id_card, name, gender, birth_date, address, phone, license_number)
                           VALUES (%s, %s, %s, %s, %s, %s, %s)
                           """, (id_card, name, gender, birth_date, address, phone, license_number))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except pymysql.IntegrityError:
            return False
        except Exception as e:
            print(f"添加司机失败: {e}")
            return False

    def get_driver(self, id_card: str) -> Optional[Dict]:
        """获取司机信息"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM drivers WHERE id_card = %s", (id_card,))
            row = cursor.fetchone()
            cursor.close()
            conn.close()
            return dict(row) if row else None
        except Exception as e:
            print(f"获取司机失败: {e}")
            return None

    def search_drivers(self, keyword: str = "") -> List[Dict]:
        """搜索司机"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            if keyword:
                cursor.execute("""
                               SELECT *
                               FROM drivers
                               WHERE id_card LIKE %s
                                  OR name LIKE %s
                                  OR phone LIKE %s
                                  OR license_number LIKE %s
                               ORDER BY name
                               """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))
            else:
                cursor.execute("SELECT * FROM drivers ORDER BY name")

            rows = cursor.fetchall()
            cursor.close()
            conn.close()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"搜索司机失败: {e}")
            return []

    def update_driver(self, id_card: str, **kwargs) -> bool:
        """更新司机信息"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            updates = []
            params = []

            allowed_fields = ['name', 'gender', 'birth_date', 'address', 'phone', 'license_number']

            for field, value in kwargs.items():
                if field in allowed_fields and value is not None:
                    updates.append(f"{field} = %s")
                    params.append(value)

            if not updates:
                cursor.close()
                conn.close()
                return False

            params.append(id_card)
            sql = f"UPDATE drivers SET {', '.join(updates)} WHERE id_card = %s"
            cursor.execute(sql, params)
            conn.commit()
            success = cursor.rowcount > 0
            cursor.close()
            conn.close()
            return success
        except Exception as e:
            print(f"更新司机失败: {e}")
            return False

    # ========== 租赁信息相关方法 ==========

    def add_rental(self, plate_number: str, customer_id_card: str, rental_mode: str,
                   rental_rate: float, rental_period: int, deposit: float, start_date: str,
                   driver_id_card: Optional[str] = None) -> bool:
        """添加租赁记录"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            # 检查车辆是否可用
            vehicle = self.get_vehicle(plate_number)
            if not vehicle or vehicle['vehicle_status'] != '可用':
                return False

            cursor.execute("""
                           INSERT INTO rentals (plate_number, customer_id_card, driver_id_card, rental_mode,
                                                rental_rate, rental_period, deposit, start_date)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                           """, (plate_number, customer_id_card, driver_id_card, rental_mode,
                                 rental_rate, rental_period, deposit, start_date))

            # 更新车辆状态为已租
            cursor.execute("UPDATE vehicles SET vehicle_status = '已租' WHERE plate_number = %s", (plate_number,))

            conn.commit()
            cursor.close()
            conn.close()
            return True
        except Exception as e:
            print(f"添加租赁失败: {e}")
            return False

    def get_rental(self, rental_id: int) -> Optional[Dict]:
        """获取租赁信息"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM rentals WHERE rental_id = %s", (rental_id,))
            row = cursor.fetchone()
            cursor.close()
            conn.close()
            return dict(row) if row else None
        except Exception as e:
            print(f"获取租赁信息失败: {e}")
            return None

    def search_rentals(self, keyword: str = "", status: str = None) -> List[Dict]:
        """搜索租赁记录"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            conditions = []
            params = []

            if keyword:
                conditions.append("(r.plate_number LIKE %s OR c.name LIKE %s OR d.name LIKE %s)")
                params.extend([f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"])

            if status:
                conditions.append("r.status = %s")
                params.append(status)

            where_clause = " AND ".join(conditions) if conditions else "1=1"

            cursor.execute(f"""
                SELECT r.*, v.vehicle_name, c.name as customer_name, d.name as driver_name
                FROM rentals r
                LEFT JOIN vehicles v ON r.plate_number = v.plate_number
                LEFT JOIN customers c ON r.customer_id_card = c.id_card
                LEFT JOIN drivers d ON r.driver_id_card = d.id_card
                WHERE {where_clause}
                ORDER BY r.start_date DESC
            """, params)

            rows = cursor.fetchall()
            cursor.close()
            conn.close()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"搜索租赁记录失败: {e}")
            return []

    def return_vehicle(self, rental_id: int, return_date: str, actual_amount: float) -> bool:
        """退租还车"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            # 获取租赁信息
            rental = self.get_rental(rental_id)
            if not rental:
                return False

            # 更新租赁记录
            cursor.execute("""
                           UPDATE rentals
                           SET return_date   = %s,
                               actual_amount = %s,
                               status        = '已完成'
                           WHERE rental_id = %s
                           """, (return_date, actual_amount, rental_id))

            # 更新车辆状态为可用
            cursor.execute("UPDATE vehicles SET vehicle_status = '可用' WHERE plate_number = %s",
                           (rental['plate_number'],))

            conn.commit()
            cursor.close()
            conn.close()
            return True
        except Exception as e:
            print(f"退租还车失败: {e}")
            return False

    # ========== 报表统计方法 ==========

    def get_rental_statistics(self, start_date: str = None, end_date: str = None) -> Dict:
        """获取租赁统计"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            conditions = ["status = '已完成'"]
            params = []

            if start_date:
                conditions.append("return_date >= %s")
                params.append(start_date)
            if end_date:
                conditions.append("return_date <= %s")
                params.append(end_date)

            where_clause = " AND ".join(conditions)

            # 总租赁次数
            cursor.execute(f"SELECT COUNT(*) as total FROM rentals WHERE {where_clause}", params)
            total = cursor.fetchone()['total']

            # 总租金收入
            cursor.execute(f"SELECT SUM(actual_amount) as total_amount FROM rentals WHERE {where_clause}", params)
            total_amount = cursor.fetchone()['total_amount'] or 0

            # 平均租金
            avg_amount = total_amount / total if total > 0 else 0

            cursor.close()
            conn.close()

            return {
                'total_rentals': total,
                'total_revenue': float(total_amount),
                'average_revenue': float(avg_amount)
            }
        except Exception as e:
            print(f"获取租赁统计失败: {e}")
            return {'total_rentals': 0, 'total_revenue': 0, 'average_revenue': 0}

    def get_vehicle_status_summary(self) -> Dict:
        """获取车辆状况汇总"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                           SELECT vehicle_status, COUNT(*) as count
                           FROM vehicles
                           GROUP BY vehicle_status
                           """)

            rows = cursor.fetchall()
            cursor.close()
            conn.close()

            summary = {}
            for row in rows:
                summary[row['vehicle_status']] = row['count']

            return summary
        except Exception as e:
            print(f"获取车辆状况汇总失败: {e}")
            return {}

