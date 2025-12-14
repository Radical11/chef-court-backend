from django.urls import path
from .views_auth import SignupView
from .views import (
    CaseSubmitView, CaseListView, CaseApproveView, CaseRejectView,
    VoteCreateView, VoteResultsView, CaseEditView
)

urlpatterns = [
    path('auth/signup/', SignupView.as_view(), name='signup'),

    path('case/submit/', CaseSubmitView.as_view(), name='case-submit'),
    path('case/all/', CaseListView.as_view(), name='case-list'),
    path('case/edit/<int:pk>/', CaseEditView.as_view(), name='case-edit'),
    path('case/approve/<int:pk>/', CaseApproveView.as_view(), name='case-approve'),
    path('case/reject/<int:pk>/', CaseRejectView.as_view(), name='case-reject'),

    path('jury/vote/', VoteCreateView.as_view(), name='jury-vote'),
    path('jury/results/<int:pk>/', VoteResultsView.as_view(), name='jury-results'),
]
