from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_DEFENDANT = 'defendant'
    ROLE_PLAINTIFF = 'plaintiff'
    ROLE_JUROR = 'juror'
    ROLE_JUDGE = 'judge'

    ROLE_CHOICES = [
        (ROLE_DEFENDANT, 'Defendant'),
        (ROLE_PLAINTIFF, 'Plaintiff'),
        (ROLE_JUROR, 'Juror'),
        (ROLE_JUDGE, 'Judge'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_JUROR)

    def __str__(self):
        return f"{self.username} ({self.role})"


class Case(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    STATUS_CLOSED = 'closed'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected'),
        (STATUS_CLOSED, 'Closed'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    evidence = models.FileField(upload_to='evidence/', null=True, blank=True)
    submitter = models.ForeignKey('User', on_delete=models.CASCADE, related_name='submissions')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.submitter.username}"


class Vote(models.Model):
    VOTE_GUILTY = 1
    VOTE_NOT_GUILTY = 0
    VOTE_CHOICES = [
        (VOTE_GUILTY, 'Guilty'),
        (VOTE_NOT_GUILTY, 'Not Guilty'),
    ]

    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name='votes')
    juror = models.ForeignKey('User', on_delete=models.CASCADE, related_name='votes')
    vote = models.IntegerField(choices=VOTE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('case', 'juror')

    def __str__(self):
        return f"Vote(case={self.case_id}, juror={self.juror.username}, vote={self.vote})"
