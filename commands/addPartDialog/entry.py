import adsk.core
import os
from ...lib import fusionAddInUtils as futil
from ... import config

import sys

ADDIN_DIR = os.path.dirname(os.path.abspath(__file__))
if ADDIN_DIR not in sys.path:
    sys.path.insert(0, ADDIN_DIR)

LIBS_DIR = os.path.join(ADDIN_DIR, 'libs')
if LIBS_DIR not in sys.path:
    sys.path.insert(0, LIBS_DIR)
    
from lookup import *
import filehandler as fh
app = adsk.core.Application.get()
ui = app.userInterface


# TODO *** Specify the command identity information. ***
CMD_ID = f'{config.COMPANY_NAME}_{config.ADDIN_NAME}_addPartDialog'
CMD_NAME = 'FTC COTS Importer'
CMD_Description = 'A Fusion Add-In to download and import a COTS part'
# Specify that the command will be promoted to the panel.
IS_PROMOTED = True

# TODO *** Define the location where the command button will be created. ***
# This is done by specifying the workspace, the tab, and the panel, and the 
# command it will be inserted beside. Not providing the command to position it
# will insert it at the end.
WORKSPACE_ID = 'FusionSolidEnvironment'
PANEL_ID = 'SolidScriptsAddinsPanel'
COMMAND_BESIDE_ID = 'ScriptsManagerCommand'

# Resource location for command icons, here we assume a sub folder in this directory named "resources".
ICON_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resources', '')

PALETTE_URL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resources', 'html', 'palette.html').replace('\\','/')
PALETTE_ACTIVE = False

# Local list of event handlers used to maintain a reference so
# they are not released and garbage collected.
local_handlers = []

data = app.data
hub = data.activeHub

local_data = {'selection': 'None', 'used': False, 'manualSavePath': False}
cmd = None
inputs = None
results = None
    
# Executed when add-in is run.
def start():
    # Create a command Definition.
    cmd_def = ui.commandDefinitions.addButtonDefinition(CMD_ID, CMD_NAME, CMD_Description, ICON_FOLDER)

    # Define an event handler for the command created event. It will be called when the button is clicked.
    futil.add_handler(cmd_def.commandCreated, command_created)

    # ******** Add a button into the UI so the user can run the command. ********
    # Get the target workspace the button will be created in.
    workspace = ui.workspaces.itemById(WORKSPACE_ID)

    # Get the panel the button will be created in.
    panel = workspace.toolbarPanels.itemById(PANEL_ID)

    # Create the button command control in the UI after the specified existing command.
    control = panel.controls.addCommand(cmd_def, COMMAND_BESIDE_ID, False)

    # Specify if the command is promoted to the main toolbar. 
    control.isPromoted = IS_PROMOTED


# Executed when add-in is stopped.
def stop():
    # Get the various UI elements for this command
    workspace = ui.workspaces.itemById(WORKSPACE_ID)
    panel = workspace.toolbarPanels.itemById(PANEL_ID)
    command_control = panel.controls.itemById(CMD_ID)
    command_definition = ui.commandDefinitions.itemById(CMD_ID)

    # Delete the button command control
    if command_control:
        command_control.deleteMe()

    # Delete the command definition
    if command_definition:
        command_definition.deleteMe()


# Function that is called when a user clicks the corresponding button in the UI.
# This defines the contents of the command dialog and connects to the command related events.
def command_created(args: adsk.core.CommandCreatedEventArgs):
    # General logging for debug.
    futil.log(f'{CMD_NAME} Command Created Event')

    global inputs
    
    # https://help.autodesk.com/view/fusion360/ENU/?contextId=CommandInputs
    inputs = args.command.commandInputs
    doc = app.activeDocument

    # TODO Define the dialog for your command by adding different inputs to the command.

    # Vendor
    vendorDropdown = inputs.addDropDownCommandInput("vendor", "Vendor", adsk.core.DropDownStyles.TextListDropDownStyle) # type: ignore
    vendors = vendorDropdown.listItems
    #vendors.add("REV Robotics", True)
    vendors.add("GoBilda", True)
    # vendors.add("AndyMark", False)
    # vendors.add("Axon Robotics", False)
    # vendors.add("Studica", False)
    
    # Part Name / SKU
    inputs.addStringValueInput('searchTerm', 'Name or SKU', '')
    
    # Search Button
    searchBtn = inputs.addBoolValueInput('searchBtn', "Search", False)
    searchBtn.isFullWidth = True
    
    # Selected Item
    itemLabel = inputs.addStringValueInput('item', 'Selected Item', "None")
    itemLabel.isReadOnly = True
    
    # Project
    projectDropdown = inputs.addDropDownCommandInput('project', "Project", adsk.core.DropDownStyles.TextListDropDownStyle) # type: ignore
    projects = projectDropdown.listItems
    for project in hub.dataProjects:
        projects.add(project.name, True if doc.dataFile and doc.dataFile.parentProject.name == project.name else False)
    
    # Save Path
    savePathInput = inputs.addStringValueInput('savePath', 'Save Path', "parts/GoBilda/")
    savePathInput.tooltip = 'Folder path in this project to save the model in, seperated by "/"'
    
    # Trigger
    trigger = inputs.addBoolValueInput('trigger', '', False, '', False)
    trigger.isVisible = False

    # TODO Connect to the events that are needed by this command.
    futil.add_handler(args.command.execute, command_execute, local_handlers=local_handlers)
    futil.add_handler(args.command.inputChanged, command_input_changed, local_handlers=local_handlers)
    futil.add_handler(args.command.executePreview, command_preview, local_handlers=local_handlers)
    futil.add_handler(args.command.validateInputs, command_validate_input, local_handlers=local_handlers)
    futil.add_handler(args.command.destroy, command_destroy, local_handlers=local_handlers)


# This event handler is called when the user clicks the OK button in the command dialog or 
# is immediately called after the created event not command inputs were created for the dialog.
def command_execute(args: adsk.core.CommandEventArgs):
    # General logging for debug.
    futil.log(f'{CMD_NAME} Command Execute Event')

    # TODO ******************************** Your code here ********************************

    # Get a reference to your command's inputs.
    inputs = args.command.commandInputs
    vendor = adsk.core.DropDownCommandInput.cast(inputs.itemById('vendor')).selectedItem.name
    project = adsk.core.DropDownCommandInput.cast(inputs.itemById("project")).selectedItem.name
    savePath = adsk.core.StringValueCommandInput.cast(inputs.itemById('savePath')).value

    # Do something interesting
    handle_item(vendor, local_data['selection'], results, project, savePath)


# This event handler is called when the command needs to compute a new preview in the graphics window.
def command_preview(args: adsk.core.CommandEventArgs):
    # General logging for debug.
    futil.log(f'{CMD_NAME} Command Preview Event')
    inputs = args.command.commandInputs


# This event handler is called when the user changes anything in the command dialog
# allowing you to modify values of other inputs based on that change.
def command_input_changed(args: adsk.core.InputChangedEventArgs):
    changed_input = args.input
    inputs = args.inputs
    
    if changed_input.id == 'vendor' and not local_data['manualSavePath']:
        adsk.core.StringValueCommandInput.cast(inputs.itemById('savePath')).value = f'parts/{adsk.core.DropDownCommandInput.cast(inputs.itemById('vendor')).selectedItem.name}/'
        
    if changed_input.id == 'savePath' and adsk.core.StringValueCommandInput.cast(inputs.itemById('savePath')).value != f'parts/{adsk.core.DropDownCommandInput.cast(inputs.itemById('vendor')).selectedItem.name}/':
        local_data['manualSavePath'] = True
    
    if adsk.core.StringValueCommandInput.cast(inputs.itemById('searchTerm')).value != "":
        pass
    
    if changed_input.id == "searchBtn" and adsk.core.BoolValueCommandInput.cast(changed_input).value:
        show_search_palette(
            adsk.core.Application.get().userInterface,
            adsk.core.DropDownCommandInput.cast(inputs.itemById('vendor')).selectedItem.name,
            adsk.core.StringValueCommandInput.cast(inputs.itemById('searchTerm')).value
            )
        adsk.core.BoolValueCommandInput.cast(changed_input).value = False
        
    if changed_input.id == 'trigger' and local_data['used']:
        itemLabel = adsk.core.StringValueCommandInput.cast(inputs.itemById('item'))
        itemLabel.value = local_data['selection']
        
    # General logging for debug.
    futil.log(f'{CMD_NAME} Input Changed Event fired from a change to {changed_input.id}')


# This event handler is called when the user interacts with any of the inputs in the dialog
# which allows you to verify that all of the inputs are valid and enables the OK button.
def command_validate_input(args: adsk.core.ValidateInputsEventArgs):
    # General logging for debug.
    #futil.log(f'{CMD_NAME} Validate Input Event')

    inputs = args.inputs
    
    # Verify the validity of the input values. This controls if the OK button is enabled or not.
    #valueInput = inputs.itemById('value_input')
    #if valueInput.value >= 0:
    #    args.areInputsValid = True
    #else:
    #    args.areInputsValid = False
    
    try:
        vendor = adsk.core.DropDownCommandInput.cast(inputs.itemById('vendor')).selectedItem.name
        project = adsk.core.DropDownCommandInput.cast(inputs.itemById('project')).selectedItem.name
        savePath = adsk.core.StringValueCommandInput.cast(inputs.itemById('savePath')).value
        if local_data['selection'] != 'None' and len(savePath.split('/')) >= 1 and results is not None:
            args.areInputsValid = True
        else:
            args.areInputsValid = False
        
    except:
        args.areInputsValid = False
        

# This event handler is called when the command terminates.
def command_destroy(args: adsk.core.CommandEventArgs):
    # General logging for debug.
    futil.log(f'{CMD_NAME} Command Destroy Event')
    palette = ui.palettes.itemById("searchResultsPalette")
    if palette:
        palette.deleteMe()
    global local_handlers
    local_handlers = []

class SearchPaletteHandler(adsk.core.HTMLEventHandler):
    def __init__(self, vendor: str, searchTerm: str, results):
        super().__init__()
        self.vendor = vendor
        self.searchTerm = searchTerm
        self.results = results
        app.log('handler created')
    def notify(self, args):
        if args.action == 'paletteReady':
            results = lookup(self.vendor, self.searchTerm)
            #app.log(str(results))
        
            args.sender.sendInfoToHTML("searchResults", json.dumps(results))
            
        elif args.action == 'itemSelected':
            palette = ui.palettes.itemById("searchResultsPalette")
            if palette:
                palette.deleteMe()
            htmlArgs = adsk.core.HTMLEventArgs.cast(args)    
            item = json.loads(htmlArgs.data)['selection']
            app.log(f" python recieved {item}")
            local_data['selection'] = item
            local_data['used'] = True
            trigger = adsk.core.BoolValueCommandInput.cast(inputs.itemById('trigger')) if inputs else None
            if trigger:
                trigger.value = not trigger.value
            #handle_item(self.vendor, item, self.results)
            
            
    
        

def show_search_palette(ui: adsk.core.UserInterface, vendor: str, searchTerm: str):
    global results
    palette_id = 'searchResultsPalette'
    
    palette = ui.palettes.itemById(palette_id)
    
    width, height = (400, 300)
    if not palette:
        palette = ui.palettes.add(
            palette_id,
            'Search Results',
            PALETTE_URL,
            True,   # isVisible
            False,   # showCloseButton
            True,   # isResizable
            width,
            height
        )
        palette.dockingOption = adsk.core.PaletteDockingOptions.PaletteDockOptionsToVerticalAndHorizontal # type: ignore
        palette.dockingState = adsk.core.PaletteDockingStates.PaletteDockStateBottom; # type: ignore
        
    results = lookup(vendor, searchTerm)
    handler = SearchPaletteHandler(vendor, searchTerm, results)
    palette.incomingFromHTML.add(handler)
    local_handlers.append(handler)
    app.log("handler attached")
    palette.isVisible = True
    
    #app.log(str(results))
    
    
        
    palette.sendInfoToHTML("searchResults", json.dumps(results))
    
def handle_item(vendor: str, item: str, results, project: str, savePath: str):
    link = results[item]['step_link']
    file_type = 'zip' if vendor == 'GoBilda' else 'step'
    path = f"{ADDIN_DIR}/temp/{item}-{results[item]['sku']}.{file_type}"
    app.log(f'downloading {path} from {link}')
    fh.download_file(link, path)
    app.log(path)
    
    if file_type == 'zip':
        app.log('unzipping')
        path = fh.unzip(path)
        
    app.log(path)        
    importManager = app.importManager
    
    importOptions = importManager.createSTEPImportOptions(path)
    
    newDoc = importManager.importToNewDocument(importOptions)
    
    projectObj = next((item for item in hub.dataProjects if item.name == project), None)
    if not projectObj: raise TypeError('Project Not Found')
    
    root = projectObj.rootFolder
    
    curFolder = root
    
    tree = savePath.split('/')
    if tree[-1] == '':
        tree.pop()
    
    for subfolder in tree:
        subfolderObj = find_subfolder_by_name(curFolder, subfolder)
        if not subfolderObj:
            curFolder.dataFolders.add(subfolder)
        curFolder = curFolder.dataFolders.itemByName(subfolder)

    fh.clear_temp()
        
        
                
            
    
    newDoc.saveAs(
        f"{item} - {results[item]['sku']}",
        curFolder,
        "",
        ""
    )
    
def find_subfolder_by_name(parent: adsk.core.DataFolder, subfolder: str):
    for folder in parent.dataFolders:
        if folder.name == subfolder:
            return folder
    return None
    
    
    