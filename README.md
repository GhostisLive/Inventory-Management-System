# 📦 Inventory Management System v2.0

A professional, feature-rich inventory management system built with Python and PyQt5, featuring a beautiful dark gradient UI, real-time stock tracking, production management, and comprehensive analytics.

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![PyQt5](https://img.shields.io/badge/PyQt5-5.15%2B-orange)

## ✨ Features

### 📋 Item Templates Management
- Create and manage item templates with required materials
- Define material quantities and units for each template
- Edit, delete, and view detailed template information
- Search and filter templates with real-time updates
- Serial number tracking for all items

### 📦 Stock Management
- Real-time stock tracking with quantity and unit management
- Color-coded status indicators (Good, Medium, Low, Critical, Zero Stock)
- Add, update, and remove materials from inventory
- Search and filter stock items
- Low stock alerts and notifications
- Zero stock prevention for production

### 🏭 Production Management
- Produce items based on templates
- Automatic material deduction from stock
- Production feasibility checking
- Zero stock detection and prevention
- Maximum production calculation
- Quick restock functionality
- Production history tracking
- Use/Sell finished items tracking

### 📊 Analytics & Reports
- Real-time dashboard with key metrics
- Production capacity monitoring
- Most used materials tracking
- Low stock alerts
- Production summary statistics
- Database statistics and information
- Export capabilities for inventory and templates

### 💾 Database Features
- SQLite database for persistent storage
- Production history logging (30-day retention)
- Stock movement tracking
- Auto-save functionality (every 30 seconds)
- Database backup capabilities
- Comprehensive data integrity

### 🎨 Modern UI/UX
- Beautiful dark gradient theme
- Smooth animations and transitions
- Responsive layout with resizable panels
- Interactive tables with sorting and filtering
- Color-coded status indicators
- Intuitive navigation with tabbed interface
- Progress indicators for long operations
- Tooltips and contextual help

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/inventory_management.git
cd inventory_management
```

2. **Create a virtual environment** (recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
python main.py
```

## 📁 Project Structure

```
inventory_management /
├── main.py                 # Main application file with UI and logic
├── database.py            # Database management and operations
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
├── LICENSE               # MIT License
├── .gitignore           # Git ignore rules
└── inventory.db         # SQLite database (auto-created)
```

## 🎯 Usage

### Creating Item Templates

1. Navigate to the **Templates** tab
2. Click **"➕ Add New Template"**
3. Enter item name and add required materials
4. Specify quantities and units for each material
5. Save the template

### Managing Stock

1. Go to the **Stock** tab
2. Click **"➕ Add Material"** to add new materials
3. Use **"📝 Update Stock"** to modify quantities
4. Monitor stock status with color-coded indicators:
   - 🔴 **ZERO STOCK**: No units available
   - 🚨 **CRITICAL**: 5 or fewer units
   - ⚠️ **Low Stock**: 10 or fewer units
   - ⚡ **Medium Stock**: 50 or fewer units
   - ✅ **Good Stock**: More than 50 units

### Production Process

1. Navigate to the **Production** tab
2. Click **"🏭 Produce Items"**
3. Select an item template
4. Enter desired quantity
5. System will automatically:
   - Check material availability
   - Prevent production if stock is zero
   - Calculate maximum possible production
   - Deduct materials from stock
   - Add finished items to inventory
   - Log production history

### Analytics & Reporting

1. Open the **Analytics** tab
2. View key metrics and statistics
3. Monitor production capacity
4. Check low stock alerts
5. Export reports as needed
6. View database information

## 🔧 Configuration

### Database Location
The SQLite database (`inventory.db`) is created automatically in the project directory.

### Auto-Save Interval
Default: 30 seconds. Can be modified in `main.py`:
```python
self.auto_save_timer.start(30000)  # milliseconds
```

### Stock Thresholds
Modify stock level thresholds in the `refresh_displays` method:
```python
if qty == 0:           # Zero stock
elif qty <= 5:         # Critical
elif qty <= 10:        # Low stock
elif qty <= 50:        # Medium stock
else:                  # Good stock
```

## 📊 Database Schema

### Tables

**item_templates**
- `id`: Primary key
- `item_name`: Template name (unique)
- `materials`: JSON data of materials and quantities

**stock**
- `id`: Primary key
- `material_name`: Material name (unique)
- `quantity`: Current quantity
- `unit`: Unit of measurement

**finished_items**
- `id`: Primary key
- `item_name`: Finished item name (unique)
- `quantity`: Current quantity

**production_log**
- `id`: Primary key
- `item_name`: Item produced/used
- `quantity`: Quantity
- `action`: Type of action (produce/use)
- `notes`: Additional information
- `timestamp`: ISO format timestamp

**stock_log**
- `id`: Primary key
- `material_name`: Material affected
- `quantity`: Quantity changed
- `movement_type`: Type (in/out)
- `notes`: Reason for movement
- `timestamp`: ISO format timestamp

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🐛 Known Issues

- Large datasets (>1000 items) may cause UI lag during refresh
- Search functionality is case-insensitive
- Emoji support depends on system font availability

## 🔮 Future Enhancements

- [ ] Multi-user support with authentication
- [ ] Cloud database integration
- [ ] Barcode scanning support
- [ ] Advanced reporting and charts
- [ ] Email notifications for low stock
- [ ] Import/Export to CSV/Excel
- [ ] Multi-language support
- [ ] Mobile companion app
- [ ] Supplier management
- [ ] Purchase order tracking

## 👨‍💻 Author

Your Name - [@GhostisLive](https://github.com/GhostisLive)

## 🙏 Acknowledgments

- PyQt5 for the amazing GUI framework
- SQLite for reliable database management
- The Python community for excellent documentation and support

## 📞 Support

For support, email rwitabratohanpal1@gmail.com or open an issue on GitHub.

---


