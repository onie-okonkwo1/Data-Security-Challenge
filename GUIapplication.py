"""
Authors: Group 1
         (Onie Okonkwo + Flores Austin + Seng Jeremiah + Williams Cade)
Assignment Title: Final Project GUI
Assignment Description: Tkinter front end for CC.py using
                        logins.txt, finance.txt, and finance2.txt
Due Date: 12/06/26
Date Created: 11/30/26
Date Last Modified: 12/06/26
"""

#Data Abstraction

from collections import namedtuple
import tkinter as tk
import CC

#Claude AI used to get color palette
GOLD = '#C59B27'
GOLD_LT = '#E6C86E'
GOLD_DIM = '#7D6324'
RED_DEEP = '#2A0508'
RED_MID = '#5A0A14'
RED_BTN = '#7B1522'
ERROR = '#FF8F8F'

#Typography settings for labels, inputs, buttons, and output panels
#    (font, size, style) or (font, size) 
FONT = 'Georgia'
F_TITLE = (FONT, 17, 'bold')
F_SUB = (FONT, 9, 'italic')
F_LABEL = (FONT, 10, 'bold')
F_ENTRY = (FONT, 10)
F_BTN = (FONT, 10, 'bold')
F_STATUS = (FONT, 10, 'italic')
F_OUTPUT = ('Courier New', 10)

#Stores [username, clearance, password] for the active session
current_user = []

#Stores cipher results before displaying them
cyphered = []

#Set up main window and top/divider/bottom frames
window = tk.Tk()
#Set window title bar text
window.title('Schwindull, DeCevem & Hydette, LLC')
#Start at 750x620 with a minimum floor, while allowing expansion
window.geometry('750x620')
window.minsize(750, 620)
window.configure(bg=RED_DEEP)

menu_frame = tk.Frame(window, bg=RED_MID, height=245, highlightthickness=0)
#Lock menu_frame height so grid rows don't stretch it unexpectedly
menu_frame.grid_propagate(False)

divider_frame = tk.Frame(window,
                         bg=GOLD,
                         height=3,
                         highlightthickness=0,
                         bd=0)

primary_frame = tk.Frame(window, bg=RED_DEEP, highlightthickness=0)

def build_full_file_name(raw_name, raw_ext):
    """
    Calculate-return function that combines raw file name and extension
    strings into a full file path, defaulting to '.txt' when blank and
    avoiding duplicate extensions.
    """
    #Trim leading and trailing spaces from both fields
    name = raw_name.strip()
    ext = raw_ext.strip()
    if name == '':
        full_name = ''
    else:
        #Use .txt when blank, or add a leading dot if missing
        if ext == '':
            ext = '.txt'
        elif not ext.startswith('.'):
            ext = '.' + ext
        #Keep name unchanged if it already ends with the extension
        if name.endswith(ext):
            full_name = name
        else:
            full_name = name + ext
    return full_name

def load_unique_logins():
    """
    Calculate-return function that reads logins.txt, skips blank or
    malformed lines, deduplicates entries, and returns a list of unique
    Logins namedtuples.
    """
    #Open logins.txt and prepare deduplication tracking
    logins_file = open('logins.txt', 'r', encoding='utf-8')
    Logins = namedtuple('Logins', ['name', 'clearance', 'password'])
    logins_list = []
    seen = []
    #Parse each non-empty comma-separated row into a Logins record
    for line in logins_file:
        clean = line.strip()
        if clean == '' or ',' not in clean:
            continue
        parts = [p.strip() for p in clean.split(',')]
        if len(parts) >= 3:
            name = ' '.join(parts[:-2])
            clearance = parts[-2].upper()
            password = parts[-1]
            entry = Logins(name, clearance, password)
            #Add record only once even if logins.txt repeats it
            if entry not in seen:
                seen.append(entry)
                logins_list.append(entry)
    logins_file.close()
    return logins_list

def clearance_check(active_user, logins_list):
    """
    Calculate-return function that filters logins_list to records allowed
    by active_user's security tier ('H' sees H/M/L, 'M' sees M/L, and 'L'
    sees only 'L').
    """
    #Determine which clearance classes this user can view
    clearance = active_user[1]
    if clearance == 'L':
        allowed_levels = ['L']
    elif clearance == 'M':
        allowed_levels = ['L', 'M']
    elif clearance == 'H':
        allowed_levels = ['L', 'M', 'H']
    else:
        allowed_levels = []
    #Keep only rows matching allowed clearance levels
    allowed = []
    for login in logins_list:
        if login.clearance in allowed_levels:
            allowed.append(login)
    return allowed

def logins_display(allowed):
    """
    Calculate-return function that formats allowed login records into a
    fixed-width monospace table string with columns for Password,
    Clearance, and Name.
    """
    header = 'Filtered Data'
    pw_w = 12
    clr_w = 11
    name_w = 18
    total_w = pw_w + clr_w + name_w
    tbl_brk = '-' * total_w
    #Keep column widths fixed so resizing never wraps rows or breaks alignment
    msg = f'{header:^{total_w}}\n\n'
    msg += f'{"Password":<{pw_w}}{"Clearance":^{clr_w}}{"Name":<{name_w}}\n'
    msg += f'{tbl_brk}\n'
    for login in allowed:
        short_name = login.name[:name_w]
        msg += (f'{login.password:<{pw_w}}'
                f'{login.clearance:^{clr_w}}'
                f'{short_name:<{name_w}}\n')
    return msg

def refresh_security_panel(event=None):
    """
    Task-void function that redraws the clearance table in security_panel
    when a resize event fires while an active user session is logged in.
    """
    #Only redraw once widgets exist and a user is logged in
    if len(current_user) >= 2 and security_panel.winfo_exists():
        logins_list = load_unique_logins()
        allowed = clearance_check(current_user, logins_list)
        message = logins_display(allowed)
        security_panel.config(state='normal')
        security_panel.delete('1.0', tk.END)
        security_panel.insert('1.0', message)
        security_panel.config(state='disabled')

def display_data():
    """
    Task-void function that displays the stored cipher result in
    cyphertext, switches the button to CLEAR DISPLAY, and disables
    additional file reads until cleared.
    """
    #Briefly unlock text box to swap text, then lock it back
    cyphertext.config(state='normal')
    cyphertext.delete('1.0', tk.END)
    if cyphered:
        cyphertext.insert('1.0', cyphered[0])
    cyphertext.config(state='disabled')
    display_button.config(text='CLEAR DISPLAY')
    display_button.config(command=clear_display)
    fileread_button.config(state='disabled')

def clear_display():
    """
    Task-void function that clears cyphertext and cyphered results,
    clears the file name entry, and resets DISPLAY and READ FILE back to
    ready states.
    """
    #Wipe cipher output and let user read another file
    cyphertext.config(state='normal')
    cyphertext.delete('1.0', tk.END)
    cyphertext.config(state='disabled')
    cyphered.clear()
    display_button.config(text='DISPLAY')
    display_button.config(state='disabled')
    display_button.config(command=display_data)
    file_name_entry.delete(0, tk.END)
    fileread_button.config(state='normal')

def logout():
    """
    Task-void function that clears the active user session, resets input
    fields and output panels, resets action buttons, and sets the status
    label to LOGGED OUT.
    """
    #Clear session state and re-enable login inputs
    current_user.clear()
    username_entry.config(state='normal')
    password_entry.config(state='normal')
    clearance_entry.config(state='normal')
    username_entry.delete(0, tk.END)
    password_entry.delete(0, tk.END)
    clearance_entry.delete(0, tk.END)
    file_name_entry.delete(0, tk.END)
    #Clear security panel text
    security_panel.config(state='normal')
    security_panel.delete('1.0', tk.END)
    security_panel.config(state='disabled')
    #Reset button states back to logged-out defaults
    login_button.config(state='normal')
    logout_button.config(state='disabled')
    fileread_button.config(state='disabled')
    #Clear cipher panel and stored results
    cyphertext.config(state='normal')
    cyphertext.delete('1.0', tk.END)
    cyphertext.config(state='disabled')
    cyphered.clear()
    #Update status and reset display button
    error_label.config(text='LOGGED OUT', fg=GOLD_LT)
    display_button.config(text='DISPLAY')
    display_button.config(state='disabled')
    display_button.config(command=display_data)

def get_login_info():
    """
    Task-void function that validates username, password, and security
    class against logins.txt, starts the active session on match, and
    populates security_panel with allowed records.
    """
    #Read and clean login fields from the UI
    username = username_entry.get().strip()
    user_password = password_entry.get().strip()
    user_clearance = clearance_entry.get().strip().upper()
    #Load unique login records from logins.txt
    logins_list = load_unique_logins()
    #Make sure all three fields match on the same record
    login_successful = False
    for login in logins_list:
        if (
            username.lower() == login.name.lower()
            and user_password == login.password
            and user_clearance == login.clearance
        ):
            login_successful = True
    if login_successful:
        #Lock login controls and enable session actions
        login_button.config(state='disabled')
        logout_button.config(state='normal')
        fileread_button.config(state='normal')
        current_user.clear()
        current_user.extend([username, user_clearance, user_password])
        error_label.config(text='LOGIN SUCCESSFUL', fg=GOLD_LT)
        username_entry.config(state='disabled')
        password_entry.config(state='disabled')
        clearance_entry.config(state='disabled')
        #Show allowed users on the right clearance panel
        allowed = clearance_check(current_user, logins_list)
        message = logins_display(allowed)
        security_panel.config(state='normal')
        security_panel.delete('1.0', tk.END)
        security_panel.insert('1.0', message)
        security_panel.config(state='disabled')
    else:
        #Keep login available and show failure message
        login_button.config(state='normal')
        error_label.config(text='LOGIN FAILED', fg=ERROR)

def get_convertfile():
    """
    Task-void function that builds the target file name, auto-detects
    encrypt vs. decrypt from file structure, calls CC.encrypt_or_decrypt,
    and stores the result or reports errors.
    """
    cyphered.clear()
    files = build_full_file_name(file_name_entry.get(),
                                 file_type_entry.get())
    try:
        #Check if lines have 7 fields to auto-pick encrypt vs. decrypt
        openfiles = open(files, 'r', encoding='utf-8')
        info = openfiles.read()
        openfiles.close()
        command = 'decrypt'
        for line in info.splitlines():
            if ' ' in line.strip():
                command = 'encrypt'
        #Pass file contents to CC.encrypt_or_decrypt so it shifts it
        cypher_result = CC.encrypt_or_decrypt(info, command)
        if cypher_result.startswith('Error'):
            filetxt = cypher_result
            error_label.config(text=filetxt, fg=ERROR)
            display_button.config(state='disabled')
        else:
            filetxt = f'File {files} opened successfully ({command})'
            cyphered.append(cypher_result)
            display_button.config(state='normal')
            error_label.config(text=filetxt, fg=GOLD_LT)
    except OSError:
        #Clear stale output if the file couldn't be opened
        filetxt = f'File {files} failed to open'
        cyphertext.config(state='normal')
        cyphertext.delete('1.0', tk.END)
        cyphertext.config(state='disabled')
        file_name_entry.delete(0, tk.END)
        display_button.config(text='DISPLAY')
        display_button.config(state='disabled')
        display_button.config(command=display_data)
        error_label.config(text=filetxt, fg=ERROR)

#Input

#Base output panels and status label (no white borders or row wrapping)
security_panel = tk.Text(master=primary_frame,
                         font=F_OUTPUT,
                         bg=RED_DEEP,
                         fg=GOLD,
                         wrap='none',
                         highlightthickness=1,
                         highlightbackground=GOLD_DIM,
                         bd=0,
                         relief='flat',
                         state='disabled')
cyphertext = tk.Text(master=primary_frame,
                     font=F_OUTPUT,
                     bg=RED_DEEP,
                     fg=GOLD,
                     wrap='word',
                     highlightthickness=1,
                     highlightbackground=GOLD_DIM,
                     bd=0,
                     relief='flat',
                     state='disabled')
error_label = tk.Label(primary_frame,
                       text='Please log in.',
                       font=F_STATUS,
                       bg=RED_DEEP,
                       fg=GOLD_LT,
                       anchor='w')
#Header labels
title_label = tk.Label(menu_frame,
                       text='DATA SECURITY SERVICES',
                       font=F_TITLE,
                       bg=RED_MID,
                       fg=GOLD)
subtitle_label = tk.Label(menu_frame,
                          text='Schwindull, DeCevem & Hydette, LLC',
                          font=F_SUB,
                          bg=RED_MID,
                          fg=GOLD_LT)
#Username label and entry
username_label = tk.Label(menu_frame,
                          text='Username',
                          font=F_LABEL,
                          bg=RED_MID,
                          fg=GOLD)
username_entry = tk.Entry(menu_frame,
                          font=F_ENTRY,
                          width=16,
                          bg=RED_DEEP,
                          fg=GOLD_LT,
                          insertbackground=GOLD,
                          disabledbackground=RED_DEEP,
                          disabledforeground=GOLD_DIM,
                          highlightthickness=1,
                          highlightbackground=GOLD_DIM,
                          highlightcolor=GOLD,
                          relief='flat')
#Password label and masked entry
password_label = tk.Label(menu_frame,
                          text='Password',
                          font=F_LABEL,
                          bg=RED_MID,
                          fg=GOLD)
password_entry = tk.Entry(menu_frame,
                          font=F_ENTRY,
                          width=16,
                          bg=RED_DEEP,
                          fg=GOLD_LT,
                          insertbackground=GOLD,
                          disabledbackground=RED_DEEP,
                          disabledforeground=GOLD_DIM,
                          highlightthickness=1,
                          highlightbackground=GOLD_DIM,
                          highlightcolor=GOLD,
                          relief='flat',
                          show='*')
#Security class label and entry
clearance_label = tk.Label(menu_frame,
                           text='Class',
                           font=F_LABEL,
                           bg=RED_MID,
                           fg=GOLD)
clearance_entry = tk.Entry(menu_frame,
                           font=F_ENTRY,
                           width=16,
                           bg=RED_DEEP,
                           fg=GOLD_LT,
                           insertbackground=GOLD,
                           disabledbackground=RED_DEEP,
                           disabledforeground=GOLD_DIM,
                           highlightthickness=1,
                           highlightbackground=GOLD_DIM,
                           highlightcolor=GOLD,
                           relief='flat')
#File name label and entry
file_name_label = tk.Label(menu_frame,
                           text='File Name',
                           font=F_LABEL,
                           bg=RED_MID,
                           fg=GOLD)
file_name_entry = tk.Entry(menu_frame,
                           font=F_ENTRY,
                           width=16,
                           bg=RED_DEEP,
                           fg=GOLD_LT,
                           insertbackground=GOLD,
                           highlightthickness=1,
                           highlightbackground=GOLD_DIM,
                           highlightcolor=GOLD,
                           relief='flat')
#File extension label and entry (defaults to .txt)
file_type_label = tk.Label(menu_frame,
                           text='Type',
                           font=F_LABEL,
                           bg=RED_MID,
                           fg=GOLD)
file_type_entry = tk.Entry(menu_frame,
                           font=F_ENTRY,
                           width=16,
                           bg=RED_DEEP,
                           fg=GOLD_LT,
                           insertbackground=GOLD,
                           highlightthickness=1,
                           highlightbackground=GOLD_DIM,
                           highlightcolor=GOLD,
                           relief='flat')
file_type_entry.insert(0, '.txt')

#Process

#Action buttons
login_button = tk.Button(menu_frame,
                         text='LOGIN',
                         font=F_BTN,
                         bg=RED_BTN,
                         fg=GOLD,
                         activebackground=RED_MID,
                         activeforeground=GOLD_LT,
                         highlightthickness=0,
                         command=get_login_info)
logout_button = tk.Button(menu_frame,
                          text='LOGOUT',
                          font=F_BTN,
                          bg=RED_BTN,
                          fg=GOLD,
                          activebackground=RED_MID,
                          activeforeground=GOLD_LT,
                          highlightthickness=0,
                          command=logout)
logout_button.config(state='disabled')
fileread_button = tk.Button(menu_frame,
                            text='READ FILE',
                            font=F_BTN,
                            bg=RED_BTN,
                            fg=GOLD,
                            activebackground=RED_MID,
                            activeforeground=GOLD_LT,
                            highlightthickness=0,
                            command=get_convertfile)
fileread_button.config(state='disabled')
display_button = tk.Button(menu_frame,
                           text='DISPLAY',
                           font=F_BTN,
                           bg=RED_BTN,
                           fg=GOLD,
                           activebackground=RED_MID,
                           activeforeground=GOLD_LT,
                           highlightthickness=0,
                           command=display_data)
display_button.config(state='disabled')
exit_button = tk.Button(menu_frame,
                        text='EXIT',
                        font=F_BTN,
                        bg=RED_BTN,
                        fg=GOLD,
                        activebackground=RED_MID,
                        activeforeground=GOLD_LT,
                        highlightthickness=0,
                        command=window.destroy)

#Let Enter trigger login and keep table clean on resize
window.bind('<Return>', lambda event: get_login_info())
window.bind('<Configure>', refresh_security_panel)

#Output

#Pack main containers
menu_frame.pack(fill='x')
divider_frame.pack(fill='x')
primary_frame.pack(fill='both', expand=True)

#Set up menu columns
menu_frame.columnconfigure((0, 1, 2, 3), weight=1, uniform='cols')

#Place title, subtitle, and entry boxes
title_label.grid(row=0, column=0, columnspan=4, pady=(10, 0))
subtitle_label.grid(row=1, column=0, columnspan=4)
username_label.grid(row=2, column=0, columnspan=1, sticky='e', padx=6)
username_entry.grid(row=2, column=1, columnspan=1, sticky='w', pady=4)
password_label.grid(row=3, column=0, columnspan=1, sticky='e', padx=6)
password_entry.grid(row=3, column=1, columnspan=1, sticky='w', pady=4)
clearance_label.grid(row=4, column=0, columnspan=1, sticky='e', padx=6)
clearance_entry.grid(row=4, column=1, columnspan=1, sticky='w', pady=4)
file_name_label.grid(row=5, column=0, columnspan=1, sticky='e', padx=6)
file_name_entry.grid(row=5, column=1, columnspan=1, sticky='w', pady=4)
file_type_label.grid(row=6, column=0, sticky='e', padx=6)
file_type_entry.grid(row=6, column=1, sticky='w', pady=4)

#Place buttons in menu_frame
login_button.grid(row=2,
                  column=2,
                  columnspan=1,
                  sticky='ew',
                  padx=6,
                  pady=2)
logout_button.grid(row=2,
                   column=3,
                   columnspan=1,
                   sticky='ew',
                   padx=6,
                   pady=2)
fileread_button.grid(row=3,
                     column=2,
                     columnspan=2,
                     sticky='ew',
                     padx=6,
                     pady=2)
display_button.grid(row=4,
                    column=2,
                    columnspan=2,
                    sticky='ew',
                    padx=6,
                    pady=2)
exit_button.grid(row=6,
                 column=2,
                 columnspan=2,
                 sticky='ew',
                 padx=6,
                 pady=2)

#Place status label and side-by-side output panels
error_label.pack(fill='x', padx=14, pady=(10, 4))
cyphertext.place(relx=0.05, rely=0.15, relheight=0.8, relwidth=0.5)
security_panel.place(relx=0.55, rely=0.15, relheight=0.8, relwidth=0.4)

#Start GUI loop
window.mainloop()

#Assumptions

    #CC.py, logins.txt, finance.txt, and finance2.txt must all sit in the
    #    same folder as GUIapplication.py.
    #Duplicate lines in logins.txt are listed once.
    #READ FILE auto-detects 'encrypt' vs. 'decrypt' from file structure
    #    and passes the file contents to CC.encrypt_or_decrypt.
    #Data Abstraction holds imports, styling, state, functions
    #Input holds status lables, output boxes, and entry boxes for
    #typing values into the program.
    #Process holds action buttons and event bindings that trigger actions.
    #Output holds all pack, grid, and place positioning calls
    #    that place widgets on screen.
