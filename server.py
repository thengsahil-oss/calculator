from flask import Flask, request, jsonify
import math

app = Flask(__name__)

# Core token database matching specific sandbox configurations
user_sandboxes = {
    "default": {
        "variables": {"x": 0.0, "y": 0.0},
        "history": []
    }
}

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({
        "status": "active",
        "engine": "Scientific Data Pipeline",
        "supported_constants": ["pi", "e"]
    })

@app.route('/api/compute', methods=['POST'])
def compute_expression():
    data = request.get_json() or {}
    expression = data.get("expression", "")
    session_id = data.get("session_id", "default")
    
    if session_id not in user_sandboxes:
        user_sandboxes[session_id] = {"variables": {"x": 0.0, "y": 0.0}, "history": []}
        
    sandbox = user_sandboxes[session_id]
    
    safe_dict = {
        "sin": math.sin, "cos": math.cos, "tan": math.tan,
        "sqrt": math.sqrt, "log": math.log10, "ln": math.log,
        "pi": math.pi, "e": math.e,
        "x": sandbox["variables"]["x"], "y": sandbox["variables"]["y"]
    }
    
    try:
        # Isolated mathematical string compilation execution
        result = eval(expression, {"__builtins__": None}, safe_dict)
        
        if isinstance(result, float):
            result = round(result, 10)
            
        sandbox["history"].append({"input": expression, "output": result})
        return jsonify({"success": True, "result": result, "variables": sandbox["variables"]})
        
    except ZeroDivisionError:
        return jsonify({"success": False, "error": "Division by zero anomaly."}), 400
    except Exception:
        return jsonify({"success": False, "error": "Invalid structural math tokens."}), 400

@app.route('/api/variable', methods=['POST'])
def update_variable():
    data = request.get_json() or {}
    var_name = data.get("name")
    var_value = data.get("value")
    session_id = data.get("session_id", "default")
    
    if var_name not in ['x', 'y']:
        return jsonify({"success": False, "error": "Variable location out of memory bounds."}), 400
        
    if session_id in user_sandboxes:
        try:
            user_sandboxes[session_id]["variables"][var_name] = float(var_value)
            return jsonify({"success": True, "updated": user_sandboxes[session_id]["variables"]})
        except ValueError:
            return jsonify({"success": False, "error": "Invalid numerical parameters configuration."}), 400

if __name__ == '__main__':
    # Flask service spins up locally at port 5000
    app.run(port=5000, debug=True)