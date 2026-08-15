from django.conf import settings
from django.db import models
from django.urls import reverse


class Task(models.Model):
    """A job posted by a client that freelancers can bid on."""


    CATEGORY_CHOICES = [
        ('Writing', 'Writing'),
        ('Design', 'Design'),
        ('Coding', 'Coding'),
        ('Marketing', 'Marketing'),
        ('Other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('Open', 'Open'),
        ('Assigned', 'Assigned'),
        ('Completed', 'Completed'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='Other')
    budget = models.DecimalField(max_digits=10, decimal_places=2)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posted_tasks',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Open')
    ai_risk_assessment = models.TextField(blank=True, null=True)  
    # Filled in automatically by the (optional) AI risk-assessment feature.
    ai_risk_assessment = models.TextField(blank=True, null=True)

    # The freelancer chosen to complete the task (set when a bid is accepted).
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='assigned_tasks',
        blank=True,
        null=True,
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('task_detail', kwargs={'pk': self.pk})


class Bid(models.Model):
    """An offer placed by a freelancer on a task."""

    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='bids')
    freelancer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bids',
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    message = models.TextField(help_text="Why are you the best person for this job?")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['amount']
        # A freelancer can only bid once per task.
        unique_together = ('task', 'freelancer')

    def __str__(self):
        return f"{self.freelancer.username} bid {self.amount} on {self.task.title}"
