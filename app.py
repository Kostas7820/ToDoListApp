# Εισάγουμε τις απαραίτητες βιβλιοθήκες του Flask και το SQLAlchemy για βάση δεδομένων
from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
import os   # για λειτουργίες σχετικές με το filesystem (paths, αρχεία)

# ---------------------------------------
# ΡΥΘΜΙΣΕΙΣ ΓΙΑ ΑΡΧΕΙΟ TASKS.txt
# ---------------------------------------

# Βρίσκουμε το path της επιφάνειας εργασίας του τρέχοντος χρήστη
DESKTOP_PATH = os.path.join(os.path.expanduser("~"), "Desktop")

# Ορίζουμε το path του αρχείου όπου θα αποθηκεύονται τα tasks επιπλέον της βάσης
TASKS_FILE = os.path.join(DESKTOP_PATH, "Tasks.txt")

# Συνάρτηση που γράφει ένα νέο task στο αρχείο Tasks.txt
def save_task_to_file(task):
    """Αποθηκεύει νέο task στο αρχείο Tasks.txt"""
    with open(TASKS_FILE, "a", encoding="utf-8") as f:
        f.write(task + "\n")


# ---------------------------------------
# ΡΥΘΜΙΣΕΙΣ FLASK & DATABASE
# ---------------------------------------

# Δημιουργία Flask εφαρμογής
app = Flask(__name__)

# Ρυθμίζουμε τη βάση δεδομένων SQLAlchemy ώστε να χρησιμοποιεί SQLite αρχείο todo.db
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'

# Δημιουργία αντικειμένου SQLAlchemy που "συνδέεται" με την Flask εφαρμογή
db = SQLAlchemy(app)


# ---------------------------------------
# ΟΡΙΣΜΟΣ ΜΟΝΤΕΛΟΥ ΒΑΣΗΣ ΔΕΔΟΜΕΝΩΝ
# ---------------------------------------

# Κλάση που αναπαριστά τον πίνακα "TodoItem" στη βάση
class TodoItem(db.Model):
    # Πρωτεύον κλειδί (αυτόματη αρίθμηση id)
    id = db.Column(db.Integer, primary_key = True)
    # Περιεχόμενο του task (μέγιστο 200 χαρακτήρες)
    content = db.Column(db.String(200))
    # Αν το task έχει ολοκληρωθεί ή όχι (True/False)
    completed = db.Column(db.Boolean, default = False)

    # Αναπαράσταση του αντικειμένου σε string μορφή (για debugging)
    def __repr__(self):
        return f'<TodoItem {self.id}>'


# ---------------------------------------
# ROUTES (ΔΙΑΔΡΟΜΕΣ/ΔΙΕΥΘΥΝΣΕΙΣ ΤΗΣ ΕΦΑΡΜΟΓΗΣ)
# ---------------------------------------

# Αρχική σελίδα "/" - δέχεται GET και POST αιτήματα
@app.route('/', methods = ['GET', 'POST'])
def index():
    if request.method == 'POST':
        # Αν ο χρήστης στείλει δεδομένα μέσω της φόρμας (π.χ. νέο task)
        content = request.form['content']  # Παίρνουμε το περιεχόμενο από το input της HTML φόρμας

        # Έλεγχος ότι το πεδίο δεν είναι κενό
        if content.strip() != '':
            # Δημιουργούμε νέο αντικείμενο TodoItem
            new_item = TodoItem(content = content)

            # Το προσθέτουμε στο session της βάσης (προσωρινά)
            db.session.add(new_item)
            # Αποθηκεύουμε μόνιμα τις αλλαγές στη βάση
            db.session.commit()

            # Αποθηκεύουμε επίσης το task και στο αρχείο Tasks.txt για λόγους backup
            save_task_to_file(content)

        # Κάνουμε redirect πίσω στην αρχική σελίδα για να ανανεωθεί η λίστα
        return redirect('/')
    else:
        # Αν είναι GET αίτημα -> εμφανίζουμε όλα τα tasks από τη βάση
        items = TodoItem.query.all()  # Παίρνουμε όλα τα αντικείμενα
        # Στέλνουμε τη λίστα tasks στο index.html template για εμφάνιση
        return render_template('index.html', items = items)


# Route για να ολοκληρώνουμε ένα task με βάση το id του
@app.route('/complete/<int:item_id>')
def complete(item_id):
    # Παίρνουμε το task με το συγκεκριμένο id ή εμφανίζουμε error 404 αν δεν υπάρχει
    item = TodoItem.query.get_or_404(item_id)
    # Αλλάζουμε την κατάσταση του σε "completed"
    item.completed = True
    # Σώζουμε την αλλαγή στη βάση
    db.session.commit()
    # Ξαναγυρνάμε στην αρχική σελίδα
    return redirect('/')


# Route για να διαγράφουμε ένα task με βάση το id του
@app.route('/delete/<int:item_id>')
def delete(item_id):
    # Παίρνουμε το task με το συγκεκριμένο id ή εμφανίζουμε error 404 αν δεν υπάρχει
    item = TodoItem.query.get_or_404(item_id)
    # Το διαγράφουμε από τη βάση
    db.session.delete(item)
    # Σώζουμε τις αλλαγές στη βάση
    db.session.commit()
    # Ξαναγυρνάμε στην αρχική σελίδα
    return redirect('/')


# ---------------------------------------
# MAIN ΕΚΚΙΝΗΣΗ ΤΗΣ ΕΦΑΡΜΟΓΗΣ
# ---------------------------------------

if __name__ == '__main__':
    # Δημιουργούμε τους πίνακες στη βάση (αν δεν υπάρχουν ήδη)
    with app.app_context():
        db.create_all()

    # Τρέχουμε την Flask εφαρμογή σε debug mode (για ευκολία ανάπτυξης)
    app.run(debug = True)