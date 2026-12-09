from django.db import models
from django.contrib.auth.hashers import check_password as verify_password
from django.contrib.auth.hashers import make_password

# Create your models here.
class User(models.Model):
    username = models.CharField(max_length=50)
    password = models.CharField(max_length=128)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    address = models.TextField()

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        if verify_password(raw_password, self.password):
            return True

        if self.password == raw_password:
            self.set_password(raw_password)
            self.save(update_fields=['password'])
            return True

        return False

    def __str__(self):
        return self.username

class Job(models.Model):

    CATEGORIES = [
        ('FULL-TIME', 'full-time'),
        ('PART-TIME', 'part-time'),
        ('INTERNSHIP', 'internship'),
        ('CONTRACT', 'contract'),
    ]

    STATUS = [
        ('ACTIVE', 'active'),
        ('INACTIVE', 'inactive'),
    ]

    job_title = models.CharField(max_length=100)
    company_name = models.CharField(max_length=50)
    job_role = models.CharField(max_length=100)

    employement_type = models.CharField(
        max_length=20,
        choices=CATEGORIES,
        default='FULL-TIME'
    )

    experienced_required = models.CharField(max_length=100)
    job_location = models.CharField(max_length=100)
    salary = models.CharField(max_length=100)
    no_of_openings = models.PositiveIntegerField()
    application_deadline = models.DateField()

    job_status = models.CharField(
        max_length=20,
        choices=STATUS,
        default='ACTIVE'
    )

    required_skills = models.CharField(max_length=100)
    apply_link = models.URLField(max_length=500, blank=True)
    company_logo = models.URLField(max_length=500, blank=True)
    job_description = models.TextField()

    customer = models.ForeignKey(
    User,
    on_delete=models.CASCADE,
    null=True,
    blank=True
    )
    def __str__(self):
        return self.job_title
class SavedJob(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE,related_name='saved_jobs')
    job=models.ForeignKey(Job, on_delete=models.CASCADE,related_name='saved_by_customers')
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('customer', 'job') #Ensure a customer can save a job only once
        
    def __str__(self):
        return f"{self.customer.username} saved {self.job.job_title}"
class AppliedJob(models.Model):
    APPLICATION_STATUS = [
        ('APPLIED', 'Applied'),
        ('UNDER REVIEW', 'Under Review'),
        ('SHORTLISTED', 'Shortlisted'),
        ('REJECTED', 'Rejected'),
        ('SELECTED', 'Selected'),
    ]

    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='applied_jobs'
    )

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='applied_by_customers'
    )

    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    mobile = models.CharField(max_length=15)
    qualification = models.CharField(max_length=100)
    experience = models.CharField(max_length=100, blank=True)
    cover_letter = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=APPLICATION_STATUS,
        default='APPLIED'
    )

    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('customer', 'job')

    def __str__(self):
        return f"{self.full_name} - {self.job.job_title}"