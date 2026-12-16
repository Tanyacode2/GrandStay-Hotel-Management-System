# GrandStay – Hotel Management System

GrandStay is a web-based Hotel Management System developed using **Python, Flask, MySQL, HTML, CSS, and JavaScript**.

It provides a centralized platform for hotel administrators to manage rooms, guests, reservations, payments, invoices, check-ins, and check-outs.

The system aims to simplify hotel operations, reduce manual work, and maintain organized hotel records.

## ✨ Features

- **Admin Dashboard:** Displays hotel statistics, room availability, booking information, and revenue details.
- **Room Management:** Add, view, update, and delete room records.
- **Guest Management:** Maintain and manage guest information.
- **Booking Management:** Create, view, update, and cancel reservations.
- **Room Availability:** Check room availability for selected booking dates.
- **Check-in Management:** Update booking and room status when guests arrive.
- **Payment Management:** Record payments using different payment methods.
- **Invoice Generation:** Generate and print guest invoices.
- **Checkout & Billing:** Calculate bills, complete bookings, and release rooms.
- **Cancellation & Refund Management:** Handle booking cancellations and applicable refunds.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Database | MySQL |
| Frontend | HTML5, CSS3, JavaScript |
| Template Engine | Jinja2 |
| Database Connector | MySQL Connector |
| Environment Management | python-dotenv |
| Testing | pytest |
| Code Editor | Visual Studio Code |

## 📂 Project Structure

```text
HotelBookingManagementSystem/
│
├── app.py
├── config.py
├── db.py
├── schema.sql
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── services/
│   ├── __init__.py
│   ├── billing_service.py
│   ├── booking_service.py
│   ├── dashboard_service.py
│   ├── guest_service.py
│   ├── payment_service.py
│   └── room_service.py
│
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── rooms.html
│   ├── guests.html
│   ├── bookings.html
│   ├── checkout.html
│   └── ...
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
└── tests/
```

*Note: The structure above is a simplified overview. Additional templates, static files, and test files may exist in the actual project.*

## 🚀 Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd HotelBookingManagementSystem
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Add your own MySQL configuration:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=hotel_booking_db
```

Use the exact variable names expected by your project's configuration code.

### 6. Set Up the Database

1. Open MySQL Workbench.
2. Open the `schema.sql` file.
3. Execute the SQL statements to create the database tables.

### 7. Run the Application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000/
```

## 🗄️ Database

GrandStay uses MySQL to store and manage hotel-related information.

The database includes records for rooms, guests, bookings, and payments, connected through appropriate database relationships.

The `schema.sql` file provides the database structure.

## 🔮 Future Enhancements

- Online guest reservation system.
- Secure authentication and role-based access.
- Online payment gateway integration.
- Automated email and booking notifications.
- Advanced hotel analytics and reports.

## 👩‍💻 Project Information

**Project Name:** GrandStay – Hotel Management System

**Project Type:** Academic / Web Development Project

**Developed Using:** Python, Flask, MySQL, HTML, CSS, and JavaScript

---

Thank you for visiting GrandStay HMS!
 