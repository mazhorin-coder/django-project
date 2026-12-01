from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.views.generic import DetailView, ListView

from .models import Employee


class IndexView(ListView):
    model = Employee
    template_name = "index.html"
    context_object_name = "employees"

    def get_queryset(self):
        return Employee.objects.prefetch_related("skills", "images").order_by(
            "-date_of_employment", "-id"
        )[:4]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_employees"] = Employee.objects.count()
        return context


class EmployeeListView(ListView):
    model = Employee
    template_name = "employees/employee_list.html"
    context_object_name = "employees"
    paginate_by = 10

    def get_queryset(self):
        return Employee.objects.prefetch_related("skills", "images").order_by("id")


class EmployeeDetailView(LoginRequiredMixin, DetailView):
    model = Employee
    template_name = "employees/employee_detail.html"
    context_object_name = "employee"

    def get_queryset(self):
        return Employee.objects.select_related("workplace").prefetch_related(
            "employeeskill_set__skill", "images"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        images = list(self.object.images.all())
        context["main_images"] = images[0] if images else None
        context["gallery_images"] = images[1:]
        return context