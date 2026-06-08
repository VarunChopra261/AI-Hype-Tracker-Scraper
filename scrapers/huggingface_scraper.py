"""
Hugging Face Scraper
Scrapes new and trending models from Hugging Face
"""

import requests
from datetime import datetime, timedelta
from typing import List, Dict
from config import HEADERS, HUGGINGFACE_API_URL, HUGGINGFACE_MODELS_URL


def is_english_text(text: str) -> bool:
    """Check if text is primarily English (ASCII characters)"""
    if not text:
        return True
    ascii_count = sum(1 for c in text if ord(c) < 128)
    total_count = len(text)
    return (ascii_count / total_count) > 0.7 if total_count > 0 else True


def scrape_huggingface_trending() -> List[Dict]:
    """Scrape trending models from Hugging Face API"""
    models = []
    
    try:
        # Use the API to get recently updated models sorted by likes
        params = {
            "sort": "likes",
            "direction": "-1",
            "limit": 50,
        }
        
        response = requests.get(HUGGINGFACE_API_URL, params=params, headers=HEADERS, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        for model in data:
            model_data = extract_model_data(model)
            if model_data:
                models.append(model_data)
                
    except requests.RequestException as e:
        print(f"Error fetching Hugging Face API: {e}")
    except Exception as e:
        print(f"Error parsing Hugging Face data: {e}")
    
    return models


def scrape_huggingface_new() -> List[Dict]:
    """Scrape newly created models from Hugging Face"""
    models = []
    
    try:
        # Get models sorted by creation date
        params = {
            "sort": "createdAt",
            "direction": "-1",
            "limit": 50,
            "full": "true",
        }
        
        response = requests.get(HUGGINGFACE_API_URL, params=params, headers=HEADERS, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        # Filter to last 7 days
        week_ago = datetime.now() - timedelta(days=7)
        
        for model in data:
            created_at = model.get("createdAt", "")
            if created_at:
                try:
                    created_date = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
                    if created_date.replace(tzinfo=None) < week_ago:
                        continue
                except:
                    pass
            
            model_data = extract_model_data(model)
            if model_data:
                model_data["is_new"] = True
                models.append(model_data)
                
    except requests.RequestException as e:
        print(f"Error fetching new Hugging Face models: {e}")
    
    return models


def scrape_huggingface_by_task(task: str) -> List[Dict]:
    """Scrape models by specific task"""
    models = []
    
    try:
        params = {
            "pipeline_tag": task,
            "sort": "likes",
            "direction": "-1",
            "limit": 20,
        }
        
        response = requests.get(HUGGINGFACE_API_URL, params=params, headers=HEADERS, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        for model in data:
            model_data = extract_model_data(model)
            if model_data:
                model_data["task"] = task
                models.append(model_data)
                
    except requests.RequestException as e:
        print(f"Error fetching HF models for task {task}: {e}")
    
    return models


def extract_model_data(model: Dict) -> Dict:
    """Extract relevant data from a model object"""
    
    model_id = model.get("modelId") or model.get("id", "")
    if not model_id:
        return None
    
    # Parse author and model name
    parts = model_id.split("/")
    if len(parts) == 2:
        author, name = parts
    else:
        author = ""
        name = model_id
    
    # Get tags and pipeline
    tags = model.get("tags", [])
    pipeline_tag = model.get("pipeline_tag", "")
    
    # Get metrics
    likes = model.get("likes", 0)
    downloads = model.get("downloads", 0)
    
    # Get dates
    created_at = model.get("createdAt", "")
    last_modified = model.get("lastModified", "")
    
    # Determine model type/category
    model_type = determine_model_type(tags, pipeline_tag, name)
    
    return {
        "source": "huggingface",
        "type": "model",
        "model_id": model_id,
        "author": author,
        "name": name,
        "url": f"https://huggingface.co/{model_id}",
        "pipeline_tag": pipeline_tag,
        "tags": tags[:10],  # Limit tags
        "model_type": model_type,
        "likes": likes,
        "downloads": downloads,
        "created_at": created_at,
        "last_modified": last_modified,
        "is_ai_related": True,  # All HF models are AI-related
        "scraped_at": datetime.now().isoformat(),
    }


def determine_model_type(tags: List[str], pipeline_tag: str, name: str) -> str:
    """Determine the type/category of a model"""
    
    name_lower = name.lower()
    tags_lower = [t.lower() for t in tags]
    
    # Check for LLMs
    if any(t in tags_lower for t in ["llm", "text-generation"]) or pipeline_tag == "text-generation":
        if any(x in name_lower for x in ["llama", "mistral", "phi", "qwen", "gemma"]):
            return "LLM"
        return "Text Generation"
    
    # Check for image models
    if any(t in tags_lower for t in ["diffusion", "stable-diffusion", "sdxl"]):
        return "Image Generation"
    if pipeline_tag in ["text-to-image", "image-to-image"]:
        return "Image Model"
    
    # Check for embeddings
    if any(t in tags_lower for t in ["sentence-transformers", "embedding"]):
        return "Embeddings"
    
    # Check for speech
    if pipeline_tag in ["automatic-speech-recognition", "text-to-speech"]:
        return "Speech"
    
    # Check for vision
    if pipeline_tag in ["image-classification", "object-detection", "image-segmentation"]:
        return "Computer Vision"
    
    # Check for NLP
    if pipeline_tag in ["text-classification", "token-classification", "question-answering"]:
        return "NLP"
    
    # Check for multimodal
    if any(t in tags_lower for t in ["multimodal", "vision-language"]):
        return "Multimodal"
    
    return pipeline_tag or "Other"


def get_all_huggingface_data() -> List[Dict]:
    """Get all Hugging Face model data"""
    print("🤗 Scraping Hugging Face trending models...")
    
    trending = scrape_huggingface_trending()
    print(f"   Found {len(trending)} trending models")
    
    print("🆕 Scraping new Hugging Face models...")
    new_models = scrape_huggingface_new()
    print(f"   Found {len(new_models)} new models (last 7 days)")
    
    # Get models from hot AI tasks
    hot_tasks = ["text-generation", "text-to-image", "automatic-speech-recognition"]
    task_models = []
    
    print("🎯 Scraping models by popular tasks...")
    for task in hot_tasks:
        task_data = scrape_huggingface_by_task(task)
        task_models.extend(task_data)
    print(f"   Found {len(task_models)} models from hot tasks")
    
    # Combine and deduplicate
    all_models = trending + new_models + task_models
    seen = set()
    unique_models = []
    for model in all_models:
        if model["model_id"] not in seen:
            seen.add(model["model_id"])
            unique_models.append(model)
    
    return unique_models


if __name__ == "__main__":
    models = get_all_huggingface_data()
    print(f"\n✅ Total Hugging Face models collected: {len(models)}")
    for model in models[:5]:
        print(f"   - {model['model_id']}: ❤️ {model.get('likes', 0)} | 📥 {model.get('downloads', 0)}")
