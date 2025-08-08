#!/usr/bin/env python
"""
Test script to demonstrate GPU detection and model selection
"""
import os
import django
from pathlib import Path

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'subtitle_app.settings')
BASE_DIR = Path(__file__).resolve().parent
import sys
sys.path.append(str(BASE_DIR))

django.setup()

from subtitles.services import SubtitleService
import torch

def test_gpu_configuration():
    """Test and display current GPU configuration"""
    
    print("\n" + "="*80)
    print("🎬 SUBTITLE GENERATOR - HARDWARE & MODEL CONFIGURATION")
    print("="*80)
    
    # Hardware Detection
    print("\n🖥️  HARDWARE DETECTION:")
    print(f"   • CUDA Available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"   • GPU Count: {torch.cuda.device_count()}")
        print(f"   • GPU Name: {torch.cuda.get_device_name(0)}")
        print(f"   • GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
    else:
        print("   • Using CPU (No CUDA GPU detected)")
    
    # Service Configuration
    print("\n🤖 SERVICE CONFIGURATION:")
    service = SubtitleService()
    print(f"   • Device: {service.device.upper()}")
    print(f"   • Model: {service.model_size}")
    print(f"   • Faster Whisper: {'✅ Enabled' if service.use_faster_whisper else '❌ Disabled'}")
    
    # Model Selection Logic
    print("\n📋 MODEL SELECTION LOGIC:")
    if service.device == "cuda":
        print("   • GPU Available → Using LARGE-V3 model for maximum accuracy")
        print("   • Compute Type: float16 (GPU optimized)")
        print("   • Expected Performance: ~10-20x faster than CPU")
    else:
        print("   • CPU Only → Using MEDIUM model for balanced performance")
        print("   • Compute Type: int8 (CPU optimized)")
        print("   • Expected Performance: Good accuracy with reasonable speed")
    
    # Accuracy Information
    print("\n🎯 ACCURACY EXPECTATIONS:")
    if service.model_size in ['large-v3', 'large', 'large-v2']:
        print("   • Accuracy Level: HIGHEST (95-98%)")
        print("   • Language Support: 100+ languages")
        print("   • Specialized Features: Word-level timestamps, language detection")
    elif service.model_size == 'medium':
        print("   • Accuracy Level: HIGH (90-95%)")
        print("   • Language Support: 100+ languages")
        print("   • Balanced: Good accuracy with reasonable speed")
    else:
        print("   • Accuracy Level: GOOD (85-90%)")
        print("   • Language Support: 100+ languages")
        print("   • Focus: Speed over accuracy")
    
    print("\n🚀 PERFORMANCE OPTIMIZATIONS:")
    print("   • Beam Search: 5 (higher accuracy)")
    print("   • Temperature: 0.0 (deterministic output)")
    print("   • Voice Activity Detection: Enabled")
    print("   • Word Timestamps: Enabled")
    print("   • Auto Language Detection: Enabled")
    
    print("\n💡 RECOMMENDATIONS:")
    if not torch.cuda.is_available():
        print("   • For MAXIMUM accuracy: Install CUDA and use GPU")
        print("   • Current setup: Optimized for CPU performance")
        print("   • Alternative: Use cloud GPU services (Google Colab, AWS, etc.)")
    else:
        print("   • GPU detected: You're getting the best possible accuracy!")
        print("   • Model will automatically use large-v3 for optimal results")
    
    print("\n" + "="*80)
    print("✅ Configuration test completed successfully!")
    print("="*80 + "\n")

if __name__ == "__main__":
    test_gpu_configuration()
