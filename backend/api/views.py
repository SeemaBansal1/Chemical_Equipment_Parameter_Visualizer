"""
API Views for Chemical Equipment Parameter Visualizer.
"""

from rest_framework import status
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from django.http import HttpResponse

from .models import UploadHistory
from .serializers import UploadHistorySerializer
from .analytics import process_csv
from .pdf_generator import generate_report


@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def upload_csv(request):
    """
    POST /api/upload/
    Accepts a CSV file, processes it, and saves analytics to database.
    """
    if 'file' not in request.FILES:
        return Response(
            {'error': 'No file provided. Please upload a CSV file.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    uploaded_file = request.FILES['file']
    
    # Validate file type
    if not uploaded_file.name.endswith('.csv'):
        return Response(
            {'error': 'Invalid file type. Please upload a CSV file.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Process CSV with Pandas
        result = process_csv(uploaded_file)
        
        # Save to database
        history = UploadHistory.objects.create(
            filename=uploaded_file.name,
            record_count=result['record_count'],
            avg_flowrate=result['stats']['avg_flowrate'],
            avg_pressure=result['stats']['avg_pressure'],
            avg_temperature=result['stats']['avg_temperature'],
            type_distribution=result['type_distribution'],
            raw_data=result['data'],
        )
        
        # Cleanup old records (keep only last 5)
        UploadHistory.cleanup_old_records(keep_count=5)
        
        return Response({
            'id': history.id,
            'filename': history.filename,
            'record_count': history.record_count,
            'stats': result['stats'],
            'type_distribution': result['type_distribution'],
            'data': result['data'],
        }, status=status.HTTP_201_CREATED)
        
    except ValueError as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        return Response(
            {'error': f'Error processing file: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def get_history(request):
    """
    GET /api/history/
    Returns the last 5 upload records.
    """
    history = UploadHistory.objects.all()[:5]
    serializer = UploadHistorySerializer(history, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def get_history_detail(request, pk):
    """
    GET /api/history/<id>/
    Returns a specific upload record.
    """
    try:
        history = UploadHistory.objects.get(pk=pk)
        serializer = UploadHistorySerializer(history)
        return Response(serializer.data)
    except UploadHistory.DoesNotExist:
        return Response(
            {'error': 'Upload record not found.'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
def generate_pdf_report(request, pk):
    """
    GET /api/report/<id>/
    Generates a PDF report for the specified upload.
    """
    try:
        history = UploadHistory.objects.get(pk=pk)
        pdf_buffer = generate_report(history)
        
        response = HttpResponse(pdf_buffer.read(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="report_{history.id}_{history.filename.replace(".csv", "")}.pdf"'
        return response
        
    except UploadHistory.DoesNotExist:
        return Response(
            {'error': 'Upload record not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': f'Error generating report: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
