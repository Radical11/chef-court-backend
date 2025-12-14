from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db import IntegrityError

from .models import Case, Vote
from .serializers import CaseSerializer, CaseCreateSerializer, VoteSerializer
from .permissions import IsJudge, IsJuror, IsSubmitterOrJudge


class CaseSubmitView(generics.CreateAPIView):
    serializer_class = CaseCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(submitter=self.request.user, status=Case.STATUS_PENDING)

class CaseListView(generics.ListAPIView):
    serializer_class = CaseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Case.objects.all().order_by('-created_at')
        if user.role == 'juror':
            return qs.filter(status=Case.STATUS_APPROVED)
        # non-jurors (judge, submitter, admin) see all
        status_q = self.request.query_params.get('status')
        if status_q:
            return qs.filter(status=status_q)
        return qs

class CaseApproveView(generics.UpdateAPIView):
    serializer_class = CaseSerializer
    permission_classes = [IsJudge]
    queryset = Case.objects.all()

    def patch(self, request, pk=None):
        case = get_object_or_404(Case, pk=pk)
        case.status = Case.STATUS_APPROVED
        case.save()
        return Response(CaseSerializer(case).data)

class CaseRejectView(generics.UpdateAPIView):
    serializer_class = CaseSerializer
    permission_classes = [IsJudge]
    queryset = Case.objects.all()

    def patch(self, request, pk=None):
        case = get_object_or_404(Case, pk=pk)
        case.status = Case.STATUS_REJECTED
        case.save()
        return Response(CaseSerializer(case).data)

class CaseEditView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CaseSerializer
    permission_classes = [IsSubmitterOrJudge]
    queryset = Case.objects.all()

class VoteCreateView(generics.CreateAPIView):
    serializer_class = VoteSerializer
    permission_classes = [IsJuror]

    def create(self, request, *args, **kwargs):
        juror = request.user
        case_id = request.data.get('case')
        vote_val = request.data.get('vote')

        if case_id is None or vote_val is None:
            return Response({'detail': 'case and vote are required'}, status=status.HTTP_400_BAD_REQUEST)

        case = get_object_or_404(Case, pk=case_id, status=Case.STATUS_APPROVED)

        try:
            vote_obj = Vote.objects.create(case=case, juror=juror, vote=int(vote_val))
        except IntegrityError:
            return Response({'detail': 'You have already voted for this case'}, status=status.HTTP_400_BAD_REQUEST)

        return Response(VoteSerializer(vote_obj).data, status=status.HTTP_201_CREATED)


class VoteResultsView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated]
    queryset = Case.objects.all()

    def get(self, request, pk=None):
        case = get_object_or_404(Case, pk=pk)
        votes = case.votes.all()
        guilty = votes.filter(vote=Vote.VOTE_GUILTY).count()
        not_guilty = votes.filter(vote=Vote.VOTE_NOT_GUILTY).count()
        total = votes.count()
        return Response({
            'case': CaseSerializer(case).data,
            'results': {'guilty': guilty, 'not_guilty': not_guilty, 'total_votes': total}
        })
