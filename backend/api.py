from flask import Flask, request, send_file
import json
from utils.download import get_donwload_string
from codex import generate_cq_obj
from utils.json import NumpyEncoder
from utils.tessellate import tessellate
from flask import jsonify
from flask_cors import CORS, cross_origin
from flask import request

from dotenv import load_dotenv

load_dotenv()


app = Flask(__name__)
cors = CORS(app)
app.config["CORS_HEADERS"] = "Content-Type"


@cross_origin()
@app.route("/cad", methods=["GET"])
def cad():
    query = request.args.get("query")
    id, obj = generate_cq_obj(query)
    try:
        # Export to STL for web viewing (lightweight mesh format)
        stl_path = f"generated/{id}.stl"
        obj.export(stl_path)
        
        # Also try tessellation for the viewer
        try:
            import cadquery as cq
            if not isinstance(obj, cq.Workplane):
                obj = cq.Workplane().add(obj)
            converted_obj = tessellate(obj)
            shapes_data = json.loads(json.dumps(converted_obj, cls=NumpyEncoder))
        except Exception as tess_error:
            print(f"Tessellation failed: {tess_error}, using STL file instead")
            shapes_data = {"stl_path": stl_path}
        
        return jsonify(
            {
                "id": id,
                "shapes": shapes_data,
            }
        )
    except Exception as e:
        import traceback
        print(f"Error: {e}")
        print(traceback.format_exc())
        return jsonify({"error": f"Something went wrong.{e}"})


@cross_origin()
@app.route("/download", methods=["GET"])
def download():
    id = request.args.get("id")
    file_type = request.args.get("file_type")
    file_path = get_donwload_string(id, file_type)
    try:
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        print(e)
        return jsonify({"error": f"Something went wrong.{e}"})


if __name__ == "__main__":
    app.run(debug=True, port=5001)
