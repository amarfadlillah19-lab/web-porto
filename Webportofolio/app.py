from flask import Flask, render_template, request, session, redirect, url_for, flash
import os
from werkzeug.utils import secure_filename
from functools import wraps
import uuid
import json
from models import db, Project, Message, Profile, Skill, Education, Experience

app = Flask(__name__)
app.config.from_object('config.Config')
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024

db.init_app(app)

# --- FILE UPLOAD VALIDATION ---
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.errorhandler(413)
def request_entity_too_large(error):
    flash('Ukuran file terlalu besar, maksimal 5MB.', 'error')
    return redirect(request.referrer or url_for('home'))


@app.route("/")
def home():
    profile = Profile.query.first()
    skills = Skill.query.all()
    educations = Education.query.order_by(Education.years.desc()).all()
    experiences = Experience.query.order_by(Experience.years.desc()).all()
    projects = Project.query.order_by(Project.created_at.desc()).all()
    return render_template("index.html", profile=profile, skills=skills, educations=educations, experiences=experiences, projects=projects)

@app.route("/about")
def about():
    profile = Profile.query.first()
    skills = []
    educations = []
    experiences = []
    if profile:
        skills = Skill.query.filter_by(profile_id=profile.id).all()
        educations = Education.query.filter_by(profile_id=profile.id).all()
        experiences = Experience.query.filter_by(profile_id=profile.id).all()
    return render_template("about.html", profile=profile, skills=skills, educations=educations, experiences=experiences)

@app.route("/portfolio")
def portfolio():
    projects = Project.query.order_by(Project.created_at.desc()).all()
    return render_template("portfolio.html", projects=projects)

@app.route("/contact", methods=['GET', 'POST'])
def contact():
    profile = Profile.query.first()
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        message_text = request.form.get('message', '').strip()
        if name and email and message_text:
            new_message = Message(name=name, email=email, message=message_text)
            db.session.add(new_message)
            db.session.commit()
            flash("Pesan berhasil dikirim!", "success")
        else:
            flash("Semua field wajib diisi.", "error")
        return redirect(url_for('home') + '#contact')
    
    return render_template("contact.html", profile=profile)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            flash("Silakan login terlebih dahulu.", "error")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route("/dashboard/login", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == app.config['ADMIN_USERNAME'] and password == app.config['ADMIN_PASSWORD']:
            session['user'] = username
            return redirect(url_for('dashboard'))
        else:
            flash("Username atau password salah", "error")
            
    return render_template("dashboard/login.html")

@app.route("/dashboard/logout")
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

@app.route("/dashboard")
@login_required
def dashboard():
    total_projects = Project.query.count()
    unread_messages = Message.query.filter_by(is_read=False).count()
    total_skills = Skill.query.count()
    recent_projects = Project.query.order_by(Project.created_at.desc()).limit(3).all()
    
    return render_template("dashboard/index.html", 
                           total_projects=total_projects,
                           unread_messages=unread_messages,
                           total_skills=total_skills,
                           recent_projects=recent_projects)


# --- DASHBOARD: PROJECTS ---

@app.route("/dashboard/projects")
@login_required
def dashboard_projects():
    projects = Project.query.order_by(Project.created_at.desc()).all()
    return render_template("dashboard/projects.html", projects=projects)

@app.route("/dashboard/projects/add", methods=['GET', 'POST'])
@login_required
def add_project():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        technologies = request.form.get('technologies')
        live_link = request.form.get('live_link')
        github_link = request.form.get('github_link')
        
        file = request.files.get('image_file')
        filename = 'default.jpg'
        if file and file.filename != '':
            if not allowed_file(file.filename):
                flash("Tipe file tidak didukung. Gunakan PNG, JPG, JPEG, GIF, atau WEBP.", "error")
                return render_template("dashboard/add_project.html")
            filename = uuid.uuid4().hex[:8] + "_" + secure_filename(file.filename)
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            
        new_project = Project(
            title=title,
            description=description,
            technologies=technologies,
            live_link=live_link,
            github_link=github_link,
            image_file=filename
        )
        db.session.add(new_project)
        db.session.commit()
        flash("Proyek berhasil ditambahkan!", "success")
        return redirect(url_for('dashboard_projects'))
        
    return render_template("dashboard/add_project.html")

@app.route("/dashboard/projects/edit/<int:id>", methods=['GET', 'POST'])
@login_required
def edit_project(id):
    project = Project.query.get_or_404(id)
    if request.method == 'POST':
        project.title = request.form.get('title')
        project.description = request.form.get('description')
        project.technologies = request.form.get('technologies')
        project.live_link = request.form.get('live_link')
        project.github_link = request.form.get('github_link')
        
        file = request.files.get('image_file')
        if file and file.filename != '':
            if not allowed_file(file.filename):
                flash("Tipe file tidak didukung. Gunakan PNG, JPG, JPEG, GIF, atau WEBP.", "error")
                return render_template("dashboard/edit_project.html", project=project)
            filename = uuid.uuid4().hex[:8] + "_" + secure_filename(file.filename)
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            project.image_file = filename
            
        db.session.commit()
        flash("Proyek berhasil diperbarui!", "success")
        return redirect(url_for('dashboard_projects'))
        
    return render_template("dashboard/edit_project.html", project=project)

@app.route("/dashboard/projects/delete/<int:id>", methods=['POST'])
@login_required
def delete_project(id):
    project = Project.query.get_or_404(id)
    db.session.delete(project)
    db.session.commit()
    flash("Proyek berhasil dihapus!", "success")
    return redirect(url_for('dashboard_projects'))


# --- DASHBOARD: PROFILE ---

@app.route("/dashboard/profile", methods=['GET', 'POST'])
@login_required
def dashboard_profile():
    profile = Profile.query.first()
    if not profile:
        profile = Profile(name="Admin", headline="-", about="-")
        db.session.add(profile)
        db.session.commit()
        
    if request.method == 'POST':
        profile.name = request.form.get('name')
        profile.headline = request.form.get('headline')
        profile.about = request.form.get('about')
        profile.email = request.form.get('email')
        profile.github_url = request.form.get('github_url')
        profile.linkedin_url = request.form.get('linkedin_url')
        
        file = request.files.get('photo')
        if file and file.filename != '':
            if not allowed_file(file.filename):
                flash("Tipe file tidak didukung. Gunakan PNG, JPG, JPEG, GIF, atau WEBP.", "error")
                return redirect(url_for('dashboard_profile'))
            filename = uuid.uuid4().hex[:8] + "_" + secure_filename(file.filename)
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            profile.photo = filename
            
        # Update skills simple parsing (comma separated)
        skills_input = request.form.get('skills')
        if skills_input is not None:
            # Delete old skills
            Skill.query.filter_by(profile_id=profile.id).delete()
            # Add new skills
            skill_names = [s.strip() for s in skills_input.split(',') if s.strip()]
            for name in skill_names:
                new_skill = Skill(name=name, profile_id=profile.id)
                db.session.add(new_skill)
                
        db.session.commit()
        flash("Profil berhasil diperbarui!", "success")
        return redirect(url_for('dashboard_profile'))
        
    skills = Skill.query.filter_by(profile_id=profile.id).all()
    skills_str = ", ".join([s.name for s in skills])
    
    educations = Education.query.filter_by(profile_id=profile.id).all()
    experiences = Experience.query.filter_by(profile_id=profile.id).all()
    
    return render_template("dashboard/profile.html", profile=profile, skills_str=skills_str, skills=skills, educations=educations, experiences=experiences)

@app.route("/dashboard/profile/education/add", methods=['POST'])
@login_required
def add_education():
    profile = Profile.query.first()
    if not profile:
        return redirect(url_for('dashboard_profile'))
        
    degree = request.form.get('degree')
    institution = request.form.get('institution')
    years = request.form.get('years')
    
    if degree and institution:
        new_edu = Education(degree=degree, institution=institution, years=years, profile_id=profile.id)
        db.session.add(new_edu)
        db.session.commit()
        flash("Riwayat pendidikan berhasil ditambahkan!", "success")
    else:
        flash("Gelar dan Institusi wajib diisi.", "error")
        
    return redirect(url_for('dashboard_profile'))

@app.route("/dashboard/profile/education/delete/<int:id>", methods=['POST'])
@login_required
def delete_education(id):
    edu = Education.query.get_or_404(id)
    db.session.delete(edu)
    db.session.commit()
    flash("Riwayat pendidikan berhasil dihapus!", "success")
    return redirect(url_for('dashboard_profile'))

@app.route("/dashboard/profile/experience/add", methods=['POST'])
@login_required
def add_experience():
    profile = Profile.query.first()
    if not profile:
        return redirect(url_for('dashboard_profile'))
        
    title = request.form.get('title')
    company = request.form.get('company')
    years = request.form.get('years')
    
    if title and company:
        new_exp = Experience(title=title, company=company, years=years, profile_id=profile.id)
        db.session.add(new_exp)
        db.session.commit()
        flash("Pengalaman kerja berhasil ditambahkan!", "success")
    else:
        flash("Posisi dan Perusahaan wajib diisi.", "error")
        
    return redirect(url_for('dashboard_profile'))

@app.route("/dashboard/profile/experience/delete/<int:id>", methods=['POST'])
@login_required
def delete_experience(id):
    exp = Experience.query.get_or_404(id)
    db.session.delete(exp)
    db.session.commit()
    flash("Pengalaman kerja berhasil dihapus!", "success")
    return redirect(url_for('dashboard_profile'))

@app.route("/dashboard/profile/skills/add", methods=['POST'])
@login_required
def add_skill():
    profile = Profile.query.first()
    if not profile:
        return redirect(url_for('dashboard_profile'))
        
    name = request.form.get('name')
    
    if name:
        new_skill = Skill(name=name, profile_id=profile.id)
        db.session.add(new_skill)
        db.session.commit()
        flash("Skill berhasil ditambahkan!", "success")
    else:
        flash("Nama skill wajib diisi.", "error")
        
    return redirect(url_for('dashboard_profile'))

@app.route("/dashboard/profile/skills/delete/<int:id>", methods=['POST'])
@login_required
def delete_skill(id):
    skill = Skill.query.get_or_404(id)
    db.session.delete(skill)
    db.session.commit()
    flash("Skill berhasil dihapus!", "success")
    return redirect(url_for('dashboard_profile'))

# --- DASHBOARD: MESSAGES ---

@app.route("/dashboard/messages")
@login_required
def dashboard_messages():
    messages = Message.query.order_by(Message.created_at.desc()).all()
    messages_data = []
    for m in messages:
        messages_data.append({
            "id": m.id,
            "name": m.name,
            "email": m.email,
            "message": m.message,
            "date": m.created_at.strftime("%b %d, %Y, %I:%M %p") if m.created_at else "",
            "shortDate": m.created_at.strftime("%b %d") if m.created_at else "",
            "is_read": m.is_read
        })
    messages_json = json.dumps(messages_data)
    return render_template("dashboard/messages.html", messages=messages, messages_json=messages_json)

@app.route("/dashboard/messages/read/<int:id>", methods=['POST'])
@login_required
def read_message(id):
    msg = Message.query.get_or_404(id)
    msg.is_read = True
    db.session.commit()
    flash("Pesan ditandai sudah dibaca.", "success")
    return redirect(url_for('dashboard_messages'))

@app.route("/dashboard/messages/delete/<int:id>", methods=['POST'])
@login_required
def delete_message(id):
    msg = Message.query.get_or_404(id)
    db.session.delete(msg)
    db.session.commit()
    flash("Pesan berhasil dihapus.", "success")
    return redirect(url_for('dashboard_messages'))


@app.route("/project/<int:id>")
def project_detail(id):
    project = Project.query.get_or_404(id)
    return render_template("project_detail.html", project=project)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)