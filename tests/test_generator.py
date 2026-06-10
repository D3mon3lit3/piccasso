import os
import tempfile
import json
from piccasso.generator import generate_image
from piccasso.janitor import janitor

def test_basic_generate():
    with tempfile.TemporaryDirectory() as tmp:
        path = generate_image("test prompt for professional image", output_dir=tmp, filename="test.png", model="openai")
        assert os.path.exists(path)
        meta_path = path + ".json"
        assert os.path.exists(meta_path)
        with open(meta_path) as f:
            meta = json.load(f)
        assert meta["worthless"] == False
        assert "prompt" in meta

def test_agent_defaults():
    with tempfile.TemporaryDirectory() as tmp:
        # Override for test
        os.environ["PICASSO_TEST_DIR"] = tmp  # if extended
        path = generate_image("agent test", agent_id="testagent", name="thumb", worthless=True)
        assert "agents/testagent" in path or tmp in path  # flexible
        meta_path = path + ".json"
        with open(meta_path) as f:
            meta = json.load(f)
        assert meta["worthless"] == True
        assert meta["agent_id"] == "testagent"

def test_janitor():
    with tempfile.TemporaryDirectory() as tmp:
        # Create dummy worthless
        img = os.path.join(tmp, "test.png")
        open(img, 'w').write("fake")
        meta = {"filepath": img, "worthless": True, "used": True, "created": 0}
        with open(img + ".json", 'w') as f:
            json.dump(meta, f)
        janitor(scan_dir=tmp, max_age_seconds=1, dry_run=False)
        assert not os.path.exists(img)
