"""
Main Application Entry Point.
------------------------------
This file initializes the Flask application, registers configurations,
and maps URL routes to templates and business logic services.
"""

from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash
from db import get_db_connection
from config import Config

from services.booking_service import (
    check_room_availability,
    book_room,
    update_booking_dates,
    get_all_bookings,
    cancel_booking,
    check_in_guest,
    get_active_bookings,
    checkout_guest
)

from services.payment_service import (
    create_payment,
    get_all_payments,
    get_unpaid_bookings,
    get_payment_by_id,
    refund_payment
)
# Determine absolute paths for templates and static folders for Windows compatibility
BASE_DIR = Path(__file__).resolve().parent

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)

# Load configuration settings
app.config.from_object(Config)
from services.room_service import (
    get_all_rooms,
    add_hotel_room,
    get_room_by_id,
    update_room,
    delete_room
)
from services.guest_service import (
    add_guest,
    get_all_guests,
    get_guest_by_id,
    update_guest,
    delete_guest,
    search_guests
)
# ==========================================
# PLACEHOLDER ROUTES (To be expanded)
# ==========================================


from services.dashboard_service import get_dashboard_stats, get_recent_bookings

@app.route("/")
def dashboard():
    stats = get_dashboard_stats()
    recent_bookings = get_recent_bookings()

    return render_template(
        "dashboard.html",
        stats=stats,
        recent_bookings=recent_bookings
    )


@app.route("/rooms")
def rooms():
    all_rooms = get_all_rooms()
    return render_template("rooms.html", rooms=all_rooms)

@app.route("/rooms/add", methods=["POST"])
def add_room():
    room_number = request.form.get("room_number")
    room_type = request.form.get("room_type")
    price = request.form.get("price_per_night")
    capacity = request.form.get("capacity")
    description = request.form.get("description", "")

    try:
        price = float(price)
        capacity = int(capacity)

        if not room_number or not room_type or price <= 0 or capacity <= 0:
            flash("Please enter valid room details.", "error")
        else:
            success = add_hotel_room(
                room_number, room_type, price, capacity, description
            )

            if success:
                flash("Room added successfully!", "success")
            else:
                flash("Unable to add room. Check room number and database.", "error")

    except (ValueError, TypeError):
        flash("Please enter valid price and capacity.", "error")

    return redirect(url_for("rooms"))


@app.route("/rooms/edit/<int:room_id>", methods=["GET", "POST"])
def edit_room(room_id):
    room = get_room_by_id(room_id)

    if not room:
        flash("Room not found!", "error")
        return redirect(url_for("rooms"))

    if request.method == "POST":
        room_number = request.form.get("room_number")
        room_type = request.form.get("room_type")
        price = request.form.get("price_per_night")
        capacity = request.form.get("capacity")
        status = request.form.get("status")
        description = request.form.get("description", "")

        try:
            price = float(price)
            capacity = int(capacity)

            if not room_number or not room_type or price <= 0 or capacity <= 0:
                flash("Please enter valid room details.", "error")
            else:
                success = update_room(
                    room_id, room_number, room_type,
                    price, capacity, status, description
                )

                if success:
                    flash("Room updated successfully!", "success")
                    return redirect(url_for("rooms"))
                else:
                    flash("Unable to update room.", "error")

        except (ValueError, TypeError):
            flash("Please enter valid price and capacity.", "error")

    return render_template("edit_room.html", room=room)


@app.route("/rooms/delete/<int:room_id>", methods=["POST"])
def delete_room_route(room_id):
    success = delete_room(room_id)

    if success:
        flash("Room deleted successfully!", "success")
    else:
        flash("Unable to delete room. It may be linked to an existing booking.", "error")

    return redirect(url_for("rooms"))

@app.route("/guests")
def guests():

    keyword = request.args.get("q", "").strip()

    if keyword:
        all_guests = search_guests(keyword)
    else:
        all_guests = get_all_guests()

    return render_template("guests.html", guests=all_guests)

@app.route("/guests/add", methods=["POST"])
def add_guest_route():
    full_name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip() or None
    phone = request.form.get("phone", "").strip()
    id_proof_type = request.form.get("id_proof_type", "").strip() or None
    id_proof_number = request.form.get("id_proof_number", "").strip() or None
    address = request.form.get("address", "").strip() or None

    if not full_name or not phone:
        flash("Full name and phone are required.", "error")
    else:
        success = add_guest(
            full_name, email, phone,
            id_proof_type, id_proof_number, address
        )

        if success:
            flash("Guest added successfully!", "success")
        else:
            flash("Unable to add guest.", "error")

    return redirect(url_for("guests"))

@app.route("/guests/edit/<int:guest_id>", methods=["GET", "POST"])
def edit_guest(guest_id):

    guest = get_guest_by_id(guest_id)

    if not guest:
        flash("Guest not found.", "error")
        return redirect(url_for("guests"))

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip() or None
        phone = request.form.get("phone", "").strip()
        id_proof_type = request.form.get("id_proof_type", "").strip() or None
        id_proof_number = request.form.get("id_proof_number", "").strip() or None
        address = request.form.get("address", "").strip() or None

        if not full_name or not phone:
            flash("Name and phone are required.", "error")
        else:
            success = update_guest(
                guest_id, full_name, email, phone,
                id_proof_type, id_proof_number, address
            )

            if success:
                flash("Guest updated successfully!", "success")
                return redirect(url_for("guests"))

            flash("Unable to update guest.", "error")

    return render_template("edit_guest.html", guest=guest)

@app.route("/guests/delete/<int:guest_id>", methods=["POST"])
def delete_guest_route(guest_id):

    success = delete_guest(guest_id)

    if success:
        flash("Guest deleted successfully!", "success")
    else:
        flash("Unable to delete guest. Guest may have existing bookings.", "error")

    return redirect(url_for("guests"))


@app.route("/bookings")
def bookings():
    all_bookings = get_all_bookings()
    all_rooms = get_all_rooms()

    return render_template(
        "bookings.html",
        bookings=all_bookings,
        rooms=all_rooms
    )

@app.route("/check-in/<int:booking_id>", methods=["POST"])
def check_in(booking_id):
    success, message = check_in_guest(booking_id)

    if success:
        flash(message, "success")
    else:
        flash(message, "danger")

    return redirect(url_for("bookings"))


@app.route("/payments")
def payments():
    all_payments = get_all_payments()
    unpaid_bookings = get_unpaid_bookings()

    return render_template(
        "payments.html",
        payments=all_payments,
        unpaid_bookings=unpaid_bookings
    )

@app.route("/bookings/create", methods=["POST"])
def create_booking_route():
    try:
        guest_info = {
            "full_name": request.form.get("full_name"),
            "email": request.form.get("email"),
            "phone": request.form.get("phone"),
            "id_proof_type": request.form.get("id_proof_type"),
            "id_proof_number": request.form.get("id_proof_number"),
            "address": request.form.get("address")
        }

        room_id = int(request.form.get("room_id"))
        check_in_date = request.form.get("check_in_date")
        check_out_date = request.form.get("check_out_date")

        result = book_room(
            guest_info,
            room_id,
            check_in_date,
            check_out_date
        )

        flash(
            f"Booking created successfully! Reference: {result['booking_reference']}",
            "success"
        )

    except ValueError as e:
        flash(str(e), "error")

    except Exception as e:
        flash(f"Booking failed: {e}", "error")

    return redirect(url_for("bookings"))


@app.route("/bookings/edit/<int:booking_id>", methods=["GET", "POST"])
def edit_booking_route(booking_id):

    if request.method == "POST":
        check_in_date = request.form.get("check_in_date")
        check_out_date = request.form.get("check_out_date")

        try:
            update_booking_dates(
                booking_id,
                check_in_date,
                check_out_date
            )

            flash("Booking dates updated successfully!", "success")

        except ValueError as e:
            flash(str(e), "error")

        except Exception as e:
            flash(f"Update failed: {e}", "error")

        return redirect(url_for("bookings"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM bookings WHERE booking_id = %s",
            (booking_id,)
        )
        booking = cursor.fetchone()
    finally:
        cursor.close()
        connection.close()

    if not booking:
        flash("Booking not found!", "error")
        return redirect(url_for("bookings"))

    return render_template(
        "edit_booking.html",
        booking=booking
    )




@app.errorhandler(404)
def page_not_found(error):
    """Custom 404 error page handler."""
    return render_template("404.html"), 404



@app.route("/payments/create", methods=["POST"])
def create_payment_route():

    booking_id = request.form.get("booking_id")
    payment_method = request.form.get("payment_method")

    try:
        result = create_payment(booking_id, payment_method)

        flash(
            f"Payment successful! Invoice: {result['invoice_number']}",
            "success"
        )

    except Exception as e:
        flash(str(e), "danger")

    return redirect(url_for("payments"))


@app.route("/invoice/<int:payment_id>")
def invoice(payment_id):

    payment = get_payment_by_id(payment_id)

    if not payment:
        flash("Invoice not found.", "danger")
        return redirect(url_for("payments"))

    return render_template(
        "invoice.html",
        payment=payment
    )

@app.route("/bookings/cancel/<int:booking_id>", methods=["POST"])
def cancel_booking_route(booking_id):

    try:
        cancel_booking(booking_id)

        # Refund payment if one exists
        refund_payment(booking_id)

        flash("Booking cancelled successfully.", "success")

    except Exception as e:
        flash(str(e), "danger")

    return redirect(url_for("bookings"))

@app.route("/checkout")
def checkout():
    active_bookings = get_active_bookings()

    return render_template(
        "checkout.html",
        bookings=active_bookings
    )

@app.route("/checkout/<int:booking_id>", methods=["POST"])
def checkout_guest_route(booking_id):

    try:
        success, message = checkout_guest(booking_id)

        if success:
            flash(message, "success")
        else:
            flash(message, "danger")

    except Exception as e:
        flash(f"Checkout failed: {str(e)}", "danger")

    return redirect(url_for("checkout"))
if __name__ == "__main__":

    import os

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=Config.FLASK_DEBUG
    )