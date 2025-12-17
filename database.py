import sqlite3
import os
from typing import List, Dict, Tuple, Optional, Any

class DatabaseManager:
    def __init__(self, db_path: str = "inventory.db"):
        """Initialize database manager with given database path"""
        self.db_path = db_path
        self.init_database()
    
    def init_database(self) -> None:
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create templates table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_name TEXT NOT NULL,
                material_name TEXT NOT NULL,
                quantity REAL NOT NULL,
                unit TEXT NOT NULL DEFAULT 'pcs',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(item_name, material_name)
            )
        ''')
        
        # Create stock table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stock (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                material_name TEXT UNIQUE NOT NULL,
                quantity REAL NOT NULL DEFAULT 0,
                unit TEXT NOT NULL DEFAULT 'pcs',
                min_stock_level REAL DEFAULT 10,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create finished_items table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS finished_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_name TEXT UNIQUE NOT NULL,
                quantity REAL NOT NULL DEFAULT 0,
                unit_cost REAL DEFAULT 0,
                selling_price REAL DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create production_log table for tracking production history
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS production_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_name TEXT NOT NULL,
                quantity REAL NOT NULL,
                action TEXT NOT NULL CHECK(action IN ('produce', 'use', 'sell', 'adjust')),
                notes TEXT,
                user_id TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create stock_movements table for detailed stock tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stock_movements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                material_name TEXT NOT NULL,
                quantity_change REAL NOT NULL,
                movement_type TEXT NOT NULL CHECK(movement_type IN ('in', 'out', 'adjust')),
                reference_type TEXT CHECK(reference_type IN ('purchase', 'production', 'adjustment', 'return')),
                reference_id TEXT,
                notes TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (material_name) REFERENCES stock(material_name)
            )
        ''')
        
        # Create triggers for updating timestamps
        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS update_templates_timestamp 
            AFTER UPDATE ON templates
            BEGIN
                UPDATE templates SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
            END
        ''')
        
        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS update_stock_timestamp 
            AFTER UPDATE ON stock
            BEGIN
                UPDATE stock SET last_updated = CURRENT_TIMESTAMP WHERE id = NEW.id;
            END
        ''')
        
        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS update_finished_items_timestamp 
            AFTER UPDATE ON finished_items
            BEGIN
                UPDATE finished_items SET last_updated = CURRENT_TIMESTAMP WHERE id = NEW.id;
            END
        ''')
        
        # Create indexes for better performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_templates_item ON templates(item_name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_templates_material ON templates(material_name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_stock_material ON stock(material_name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_production_log_timestamp ON production_log(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_stock_movements_material ON stock_movements(material_name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_stock_movements_timestamp ON stock_movements(timestamp)')
        
        conn.commit()
        conn.close()
        print("✅ Database initialized successfully")
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection with row factory for dict-like access"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def execute_query(self, query: str, params: Optional[Tuple] = None) -> Optional[List[sqlite3.Row]]:
        """Execute a query and return results"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            if query.strip().upper().startswith('SELECT'):
                results = cursor.fetchall()
                return results
            else:
                conn.commit()
                return cursor.rowcount
        except sqlite3.Error as e:
            print(f"❌ Database error: {e}")
            conn.rollback()
            return None
        finally:
            conn.close()
    
    def execute_many(self, query: str, params_list: List[Tuple]) -> Optional[int]:
        """Execute query with multiple parameter sets"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.executemany(query, params_list)
            conn.commit()
            return cursor.rowcount
        except sqlite3.Error as e:
            print(f"❌ Database error: {e}")
            conn.rollback()
            return None
        finally:
            conn.close()
    
    # Template operations
    def save_templates(self, templates: Dict[str, Dict[str, Tuple[float, str]]]) -> bool:
        """Save all templates to database"""
        try:
            # Clear existing templates
            self.execute_query("DELETE FROM templates")
            
            if templates:
                template_data = []
                for item_name, materials in templates.items():
                    for material, (qty, unit) in materials.items():
                        template_data.append((item_name, material, qty, unit))
                
                self.execute_many(
                    "INSERT INTO templates (item_name, material_name, quantity, unit) VALUES (?, ?, ?, ?)",
                    template_data
                )
            return True
        except Exception as e:
            print(f"❌ Error saving templates: {e}")
            return False
    
    def load_templates(self) -> Dict[str, Dict[str, Tuple[float, str]]]:
        """Load all templates from database"""
        try:
            rows = self.execute_query(
                "SELECT item_name, material_name, quantity, unit FROM templates ORDER BY item_name, material_name"
            )
            
            templates = {}
            if rows:
                for row in rows:
                    item_name = row['item_name']
                    material = row['material_name']
                    qty = row['quantity']
                    unit = row['unit']
                    
                    if item_name not in templates:
                        templates[item_name] = {}
                    templates[item_name][material] = (qty, unit)
            
            return templates
        except Exception as e:
            print(f"❌ Error loading templates: {e}")
            return {}
    
    # Stock operations
    def save_stock(self, stock: Dict[str, Dict[str, Any]]) -> bool:
        """Save all stock to database"""
        try:
            stock_data = []
            for material, info in stock.items():
                stock_data.append((material, info["quantity"], info["unit"]))
            
            if stock_data:
                # Use REPLACE to insert or update
                self.execute_many(
                    "REPLACE INTO stock (material_name, quantity, unit) VALUES (?, ?, ?)",
                    stock_data
                )
            return True
        except Exception as e:
            print(f"❌ Error saving stock: {e}")
            return False
    
    def load_stock(self) -> Dict[str, Dict[str, Any]]:
        """Load all stock from database"""
        try:
            rows = self.execute_query(
                "SELECT material_name, quantity, unit, min_stock_level FROM stock ORDER BY material_name"
            )
            
            stock = {}
            if rows:
                for row in rows:
                    material = row['material_name']
                    stock[material] = {
                        "quantity": row['quantity'],
                        "unit": row['unit'],
                        "min_stock_level": row['min_stock_level']
                    }
            
            return stock
        except Exception as e:
            print(f"❌ Error loading stock: {e}")
            return {}
    
    def update_stock_quantity(self, material_name: str, new_quantity: float, movement_type: str = 'adjust', notes: str = '') -> bool:
        """Update stock quantity and log the movement"""
        try:
            # Get current quantity
            current = self.execute_query(
                "SELECT quantity FROM stock WHERE material_name = ?", 
                (material_name,)
            )
            
            if current:
                old_quantity = current[0]['quantity']
                quantity_change = new_quantity - old_quantity
            else:
                old_quantity = 0
                quantity_change = new_quantity
            
            # Update stock
            self.execute_query(
                "REPLACE INTO stock (material_name, quantity) VALUES (?, ?)",
                (material_name, new_quantity)
            )
            
            # Log movement
            self.log_stock_movement(material_name, quantity_change, movement_type, notes)
            
            return True
        except Exception as e:
            print(f"❌ Error updating stock: {e}")
            return False
    
    def log_stock_movement(self, material_name: str, quantity_change: float, movement_type: str, notes: str = '') -> bool:
        """Log stock movement"""
        try:
            self.execute_query(
                "INSERT INTO stock_movements (material_name, quantity_change, movement_type, notes) VALUES (?, ?, ?, ?)",
                (material_name, quantity_change, movement_type, notes)
            )
            return True
        except Exception as e:
            print(f"❌ Error logging stock movement: {e}")
            return False
    
    def delete_stock_material(self, material_name: str) -> bool:
        """Delete a specific material from stock"""
        try:
            self.execute_query(
                "DELETE FROM stock WHERE material_name = ?",
                (material_name,)
            )
            return True
        except Exception as e:
            print(f"❌ Error deleting stock material: {e}")
            return False
        
    # Finished items operations
    def save_finished_items(self, finished_items: Dict[str, float]) -> bool:
        """Save all finished items to database"""
        try:
            finished_data = []
            for item, qty in finished_items.items():
                finished_data.append((item, qty))
            
            if finished_data:
                self.execute_many(
                    "REPLACE INTO finished_items (item_name, quantity) VALUES (?, ?)",
                    finished_data
                )
            return True
        except Exception as e:
            print(f"❌ Error saving finished items: {e}")
            return False
    
    def load_finished_items(self) -> Dict[str, float]:
        """Load all finished items from database"""
        try:
            rows = self.execute_query(
                "SELECT item_name, quantity FROM finished_items ORDER BY item_name"
            )
            
            finished_items = {}
            if rows:
                for row in rows:
                    finished_items[row['item_name']] = row['quantity']
            
            return finished_items
        except Exception as e:
            print(f"❌ Error loading finished items: {e}")
            return {}
    
    # Production logging
    def log_production(self, item_name: str, quantity: float, action: str, notes: str = '') -> bool:
        """Log production activity"""
        try:
            self.execute_query(
                "INSERT INTO production_log (item_name, quantity, action, notes) VALUES (?, ?, ?, ?)",
                (item_name, quantity, action, notes)
            )
            return True
        except Exception as e:
            print(f"❌ Error logging production: {e}")
            return False
    
    def get_production_history(self, days: int = 30, item_name: str = None) -> List[sqlite3.Row]:
        """Get production history"""
        try:
            if item_name:
                query = """
                    SELECT item_name, quantity, action, notes, timestamp 
                    FROM production_log 
                    WHERE timestamp >= datetime('now', '-{} days') 
                    AND item_name = ?
                    ORDER BY timestamp DESC
                """.format(days)
                return self.execute_query(query, (item_name,)) or []
            else:
                query = """
                    SELECT item_name, quantity, action, notes, timestamp 
                    FROM production_log 
                    WHERE timestamp >= datetime('now', '-{} days')
                    ORDER BY timestamp DESC
                """.format(days)
                return self.execute_query(query) or []
        except Exception as e:
            print(f"❌ Error getting production history: {e}")
            return []
    
    def get_stock_movements(self, material_name: str = None, days: int = 30) -> List[sqlite3.Row]:
        """Get stock movement history"""
        try:
            if material_name:
                query = """
                    SELECT material_name, quantity_change, movement_type, notes, timestamp 
                    FROM stock_movements 
                    WHERE timestamp >= datetime('now', '-{} days') 
                    AND material_name = ?
                    ORDER BY timestamp DESC
                """.format(days)
                return self.execute_query(query, (material_name,)) or []
            else:
                query = """
                    SELECT material_name, quantity_change, movement_type, notes, timestamp 
                    FROM stock_movements 
                    WHERE timestamp >= datetime('now', '-{} days')
                    ORDER BY timestamp DESC
                """.format(days)
                return self.execute_query(query) or []
        except Exception as e:
            print(f"❌ Error getting stock movements: {e}")
            return []
    
    def get_database_stats(self):
        """Get database statistics"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Count templates
            cursor.execute("SELECT COUNT(*) FROM templates")
            templates_count = cursor.fetchone()[0]
            
            # Count stock items
            cursor.execute("SELECT COUNT(*) FROM stock")
            stock_count = cursor.fetchone()[0]
            
            # Count finished items with quantity > 0
            cursor.execute("SELECT COUNT(*) FROM finished_items WHERE quantity > 0")
            finished_items_count = cursor.fetchone()[0]
            
            # Count production log entries
            cursor.execute("SELECT COUNT(*) FROM production_log")
            production_log_count = cursor.fetchone()[0]
            
            # Count stock movement log entries
            cursor.execute("SELECT COUNT(*) FROM stock_movements")
            stock_log_count = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'templates': templates_count,
                'stock': stock_count,
                'finished_items': finished_items_count,
                'production_log': production_log_count,
                'stock_log': stock_log_count
            }
        except Exception as e:
            print(f"❌ Error getting database stats: {e}")
            return {
                'templates': 0,
                'stock': 0,
                'finished_items': 0,
                'production_log': 0,
                'stock_log': 0
            }

    def get_database_state(self):
        """Get database state information"""
        try:
            import os
            from datetime import datetime
            
            # Check if database file exists
            db_file = self.db_path
            if os.path.exists(db_file):
                file_size = os.path.getsize(db_file) / (1024 * 1024)  # Convert to MB
                last_modified = datetime.fromtimestamp(os.path.getmtime(db_file)).strftime("%Y-%m-%d %H:%M:%S")
            else:
                file_size = 0
                last_modified = "File not found"
            
            # Check connection status
            try:
                conn = self.get_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                connection_status = "Connected"
                conn.close()
            except:
                connection_status = "Disconnected"
            
            return {
                'connection_status': connection_status,
                'file_size': round(file_size, 2),
                'last_modified': last_modified,
                'auto_save_enabled': True  # Since we have auto-save timer in main app
            }
        except Exception as e:
            print(f"❌ Error getting database state: {e}")
            return {
                'connection_status': 'Error',
                'file_size': 0,
                'last_modified': 'Unknown',
                'auto_save_enabled': False
            }
        
    # Analytics and reporting
    def get_low_stock_items(self, threshold: float = None) -> List[sqlite3.Row]:
        """Get items with low stock"""
        try:
            if threshold is None:
                query = "SELECT material_name, quantity, unit, min_stock_level FROM stock WHERE quantity <= min_stock_level"
                return self.execute_query(query) or []
            else:
                query = "SELECT material_name, quantity, unit, min_stock_level FROM stock WHERE quantity <= ?"
                return self.execute_query(query, (threshold,)) or []
        except Exception as e:
            print(f"❌ Error getting low stock items: {e}")
            return []
    
    def get_most_used_materials(self, days: int = 30, limit: int = 10) -> List[sqlite3.Row]:
        """Get most used materials based on stock movements"""
        try:
            query = """
                SELECT material_name, SUM(ABS(quantity_change)) as total_usage
                FROM stock_movements 
                WHERE timestamp >= datetime('now', '-{} days')
                AND movement_type = 'out'
                GROUP BY material_name
                ORDER BY total_usage DESC
                LIMIT ?
            """.format(days)
            return self.execute_query(query, (limit,)) or []
        except Exception as e:
            print(f"❌ Error getting most used materials: {e}")
            return []
    
    def get_production_summary(self, days: int = 30) -> Dict[str, Any]:
        """Get production summary statistics"""
        try:
            # Total items produced
            produced_query = """
                SELECT COUNT(*) as production_count, SUM(quantity) as total_produced
                FROM production_log 
                WHERE action = 'produce' 
                AND timestamp >= datetime('now', '-{} days')
            """.format(days)
            
            # Total items used/sold
            used_query = """
                SELECT COUNT(*) as usage_count, SUM(quantity) as total_used
                FROM production_log 
                WHERE action IN ('use', 'sell') 
                AND timestamp >= datetime('now', '-{} days')
            """.format(days)
            
            produced_result = self.execute_query(produced_query)
            used_result = self.execute_query(used_query)
            
            summary = {
                "production_count": produced_result[0]['production_count'] if produced_result else 0,
                "total_produced": produced_result[0]['total_produced'] if produced_result else 0,
                "usage_count": used_result[0]['usage_count'] if used_result else 0,
                "total_used": used_result[0]['total_used'] if used_result else 0,
                "days_analyzed": days
            }
            
            return summary
        except Exception as e:
            print(f"❌ Error getting production summary: {e}")
            return {}
    
    # Backup and maintenance
    def backup_database(self, backup_path: str) -> bool:
        """Create a backup of the database"""
        try:
            import shutil
            shutil.copy2(self.db_path, backup_path)
            print(f"✅ Database backed up to: {backup_path}")
            return True
        except Exception as e:
            print(f"❌ Error creating backup: {e}")
            return False
    
    def optimize_database(self) -> bool:
        """Optimize database by running VACUUM and ANALYZE"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.execute("VACUUM")
            conn.execute("ANALYZE")
            conn.close()
            print("✅ Database optimized successfully")
            return True
        except Exception as e:
            print(f"❌ Error optimizing database: {e}")
            return False
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get database information and statistics"""
        try:
            tables_info = {}
            
            tables = ['templates', 'stock', 'finished_items', 'production_log', 'stock_movements']
            
            for table in tables:
                count_result = self.execute_query(f"SELECT COUNT(*) as count FROM {table}")
                tables_info[table] = count_result[0]['count'] if count_result else 0
            
            # Get database file size
            db_size = os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0
            
            info = {
                "database_path": self.db_path,
                "database_size_bytes": db_size,
                "database_size_mb": round(db_size / (1024 * 1024), 2),
                "tables": tables_info
            }
            
            return info
        except Exception as e:
            print(f"❌ Error getting database info: {e}")
            return {}