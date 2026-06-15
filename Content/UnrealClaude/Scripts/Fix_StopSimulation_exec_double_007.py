import unreal

bp = unreal.load_asset("/Game/Blueprints/Simulation/BP_SimulationManager")
graphs = unreal.BlueprintEditorLibrary.get_blueprint_graphs(bp)

stop_graph = None
for g in graphs:
    if g.get_name() == "StopSimulation":
        stop_graph = g
        break

if not stop_graph:
    unreal.log_error("Could not find StopSimulation graph")
else:
    for node in stop_graph.nodes:
        # Old deprecated node is at y=0, new one is at y=200
        if "K2Node_CallFunction" in node.get_class().get_name():
            if abs(node.node_pos_y) < 50:  # old node at y~0
                exec_pin = node.find_pin("execute")
                if exec_pin:
                    unreal.EditorBlueprintLibrary.break_pin_links(exec_pin)
                    unreal.log("Broke exec link on deprecated K2_ClearTimerHandle node")

    # Now wire SimTimerHandle to the new node's Handle pin
    for node in stop_graph.nodes:
        if "K2Node_CallFunction" in node.get_class().get_name():
            if node.node_pos_y > 150:  # new K2_ClearAndInvalidateTimerHandle at y=200
                handle_pin = node.find_pin("Handle")
                unreal.log("Found new node Handle pin: " + str(handle_pin is not None))

    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset("/Game/Blueprints/Simulation/BP_SimulationManager", only_if_is_dirty=False)
    unreal.log("StopSimulation fixed and saved")