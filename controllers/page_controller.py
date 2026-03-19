from flask import render_template
from utils.debug_logger import log, log_function_call, log_function_result

class PageController:
    def pre_start(self):
        log_function_call("PageController.pre_start")
        log("Rendering pre-start page (idle screen)")
        result = render_template("pre-start.html")
        log_function_result("PageController.pre_start", "Pre-start page rendered")
        return result
    
    def start(self):
        log_function_call("PageController.start")
        log("Rendering start page")
        result = render_template("start.html")
        log_function_result("PageController.start", "Start page rendered")
        return result
    
    def voices(self):
        log_function_call("PageController.voices")
        log("Rendering voices page (start_new.html - combined layout)")
        result = render_template("start_new.html")
        log_function_result("PageController.voices", "Voices page rendered")
        return result

    def schedule(self):
        log_function_call("PageController.schedule")
        log("Rendering schedule appointment page")
        result = render_template("schedule_appointment.html")
        log_function_result("PageController.schedule", "Schedule page rendered")
        return result

    def evaluation(self):
        log_function_call("PageController.evaluation")
        log("Rendering service evaluation page")
        result = render_template("service_evaluation.html")
        log_function_result("PageController.evaluation", "Evaluation page rendered")
        return result
    
    def information(self):
        log_function_call("PageController.information")
        log("Rendering information page")
        result = render_template("information.html")
        log_function_result("PageController.information", "Information page rendered")
        return result

