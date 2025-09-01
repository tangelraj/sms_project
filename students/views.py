from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from .models import Student, Course, Enrollment
from .forms import StudentForm, CourseForm, SearchStudentForm, EnrollmentForm

# Utility: staff check
def staff_required(user):
    return user.is_staff

# CBV: Students list (with search + pagination)
class StudentListView(ListView):
    model = Student
    template_name = 'students/student_list.html'
    context_object_name = 'students'
    paginate_by = 10

    def get_queryset(self):
        qs = super().get_queryset().order_by('name')
        q = self.request.GET.get('q','').strip()
        if q:
            qs = qs.filter(name__icontains=q) | qs.filter(email__icontains=q)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['search_form'] = SearchStudentForm(self.request.GET or None)
        return ctx

# CBV: Student detail (show courses via enrollments)
class StudentDetailView(DetailView):
    model = Student
    template_name = 'students/student_detail.html'
    context_object_name = 'student'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['courses'] = [e.course for e in self.object.enrollments.select_related('course').all()]
        return ctx

# CRUD for Students (Create/Update/Delete) - staff only for demo; adjust as required
@login_required
def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Student added.")
            return redirect('students:student_list')
    else:
        form = StudentForm()
    return render(request, 'students/student_form.html', {'form': form})

@login_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Student updated.")
            return redirect('students:student_detail', pk=pk)
    else:
        form = StudentForm(instance=student)
    return render(request, 'students/student_form.html', {'form': form, 'object': student})

@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.delete()
        messages.success(request, "Student deleted.")
        return redirect('students:student_list')
    return render(request, 'students/student_confirm_delete.html', {'object': student})

# Course management: staff-only
@login_required
@user_passes_test(staff_required)
def course_create(request):
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Course added.")
            return redirect('students:course_list')
    else:
        form = CourseForm()
    return render(request, 'students/course_form.html', {'form': form})

@login_required
@user_passes_test(staff_required)
def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, "Course updated.")
            return redirect('students:course_list')
    else:
        form = CourseForm(instance=course)
    return render(request, 'students/course_form.html', {'form': form, 'object': course})

@login_required
@user_passes_test(staff_required)
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        course.delete()
        messages.success(request, "Course deleted.")
        return redirect('students:course_list')
    return render(request, 'students/course_confirm_delete.html', {'object': course})

# Simple Course list view (visible to everyone)
def course_list(request):
    courses = Course.objects.all().order_by('title')
    return render(request, 'students/course_list.html', {'courses': courses})

# Enrollment - staff only
@login_required
@user_passes_test(staff_required)
def enroll_student(request):
    if request.method == 'POST':
        form = EnrollmentForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, "Student enrolled into course.")
            except Exception:
                messages.error(request, "Enrollment already exists or error.")
            return redirect('students:student_list')
    else:
        form = EnrollmentForm()
    return render(request, 'students/enroll_form.html', {'form': form})
