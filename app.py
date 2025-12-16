from flask import Flask, render_template, redirect, request
from flask_scss import Scss
from flask_sqlalchemy import SQLAlchemy

#my app
app = Flask(__name__)
Scss(app)

# configure the SQLite database, relative to the app instance folder
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///flaskdatabase.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

#data class
class MyTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(100), nullable=False)
    complete = db.Column(db.Integer, default = 0)
    created = db.Column(db.DateTime, default=db.func.current_timestamp())

    def __repr__(self)->str:
        return f"<Task {self.id}>"

with app.app_context():
    db.create_all()


#routes
#home page
@app.route("/", methods=["POST","GET"])
def index():

    #ADD A TASK
    if request.method=="POST":
        current_task = request.form['content'] #the input we give in the html page
        new_task = MyTask(content=current_task) #using the task object we created
        try:
            db.session.add(new_task)
            db.session.commit()
            return redirect("/")
        except Exception as e:
            print(f"Error adding task: {e}")
            return f"There was an issue adding your task :(  : {e}"
    #DISPLAY ALL TASKS
    else: 
        tasks = MyTask.query.order_by(MyTask.created).all()
        return render_template("index.html", tasks=tasks)


#delete a task
@app.route("/delete/<int:id>") 
def delete(id:int):
    delete_task = MyTask.query.get_or_404(id)
    try:
        db.session.delete(delete_task)
        db.session.commit()
        return redirect("/")
    except Exception as e:
        print(f"Error deleting task: {e}")
        return f"There was a problem deleting that task :(  : {e}"
    
#update a task
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id:int):
    task = MyTask.query.get_or_404(id)
    if request.method == "POST":
        task.content = request.form['content']
        try:
            db.session.commit()
            return redirect("/")
        except Exception as e:
            print(f"Error updating task: {e}")
            return f"There was a problem updating that task :<  : {e}"
    else:
        return render_template("edit.html", task=task)

#runner & debugger
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)