import streamlit as st


def apply_styles():
    st.markdown("""
    <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        .block-container {
            padding-top: 2.5rem;
            padding-bottom: 6rem;
        }

        /* Sidebar general button styling */
        section[data-testid="stSidebar"] .stButton > button {
            border-radius: 8px;
            font-size: 0.85rem;
            transition: background 0.2s;
        }

        /* ── Conversation rows ── */

        /* Each row: tight padding, hover highlight */
        section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] {
            gap: 0 !important;
            margin-bottom: 1px !important;
            padding: 0 4px !important;
            border-radius: 6px !important;
            align-items: center !important;
        }
        section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"]:hover {
            background: rgba(0,0,0,0.04) !important;
        }

        /* Zero out column padding so all titles start at the same left edge */
        section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > * {
            padding-left: 0 !important;
            padding-right: 0 !important;
            margin-left: 0 !important;
            margin-right: 0 !important;
            min-width: 0 !important;
        }

        /* Title button — plain text, no chrome */
        section[data-testid="stSidebar"] [class*="st-key-conv_"] button {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            text-align: left !important;
            justify-content: flex-start !important;
            display: flex !important;
            align-items: center !important;
            font-size: 0.88rem !important;
            font-weight: 400 !important;
            color: inherit !important;
            padding: 5px 8px !important;
            border-radius: 6px !important;
            white-space: nowrap !important;
            overflow: hidden !important;
            text-overflow: ellipsis !important;
            width: 100% !important;
            cursor: pointer !important;
        }
        /* Force the text node inside the button to left-align */
        section[data-testid="stSidebar"] [class*="st-key-conv_"] button p,
        section[data-testid="stSidebar"] [class*="st-key-conv_"] button > div {
            text-align: left !important;
            margin: 0 !important;
            overflow: hidden !important;
            text-overflow: ellipsis !important;
            white-space: nowrap !important;
        }
        section[data-testid="stSidebar"] [class*="st-key-conv_"]:not([class*="conv_row"]) button:hover,
        section[data-testid="stSidebar"] [class*="st-key-conv_"]:not([class*="conv_row"]) button:focus {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            outline: none !important;
        }

        /* ⋯ popover: hidden until row is hovered, sits inline at the right */
        section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] [data-testid="stPopover"] button {
            opacity: 0 !important;
            background: rgba(0,0,0,0.08) !important;
            border: none !important;
            box-shadow: none !important;
            border-radius: 6px !important;
            color: #555 !important;
            padding: 0 8px !important;
            font-size: 1rem !important;
            height: 26px !important;
            min-height: unset !important;
            white-space: nowrap !important;
            transition: opacity 0.15s, background 0.15s !important;
        }
        section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"]:hover [data-testid="stPopover"] button {
            opacity: 1 !important;
        }
        section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] [data-testid="stPopover"] button:hover {
            background: rgba(0,0,0,0.15) !important;
        }
        section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] [data-testid="stPopover"] button:focus {
            box-shadow: none !important;
            outline: none !important;
        }

        /* Hide the chevron icon inside the ⋯ trigger button */
        section[data-testid="stSidebar"] [data-testid="stPopover"] button > span,
        section[data-testid="stSidebar"] [data-testid="stPopover"] button span.ejhh0er0 {
            display: none !important;
        }

        /* ── Popover menu items (Rename / Pin / Delete) ── */
        [class*="st-key-rename"] button,
        [class*="st-key-pin"] button,
        [class*="st-key-delete"] button {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            text-align: left !important;
            justify-content: flex-start !important;
            width: 100% !important;
            font-size: 0.88rem !important;
            font-weight: 400 !important;
            padding: 8px 12px !important;
            border-radius: 6px !important;
            color: inherit !important;
        }
        [class*="st-key-rename"] button:hover,
        [class*="st-key-pin"] button:hover {
            background: rgba(0,0,0,0.05) !important;
            border: none !important;
            box-shadow: none !important;
        }
        [class*="st-key-delete"] button {
            color: #e03c3c !important;
        }
        [class*="st-key-delete"] button:hover {
            background: rgba(220,50,50,0.08) !important;
            border: none !important;
            box-shadow: none !important;
        }

        /* Inline rename input — looks like the title itself became editable */
        section[data-testid="stSidebar"] [class*="st-key-rename_inline"] input {
            font-size: 0.88rem !important;
            padding: 3px 6px !important;
            height: 28px !important;
            border-radius: 6px !important;
        }
        section[data-testid="stSidebar"] [class*="st-key-rename_inline"] div[data-baseweb="input"] {
            border-radius: 6px !important;
        }

        /* Chat messages */
        .stChatMessage {
            border-radius: 16px;
            margin-bottom: 4px;
        }

        /* Welcome card */
        .welcome-card {
            text-align: center;
            padding: 4rem 2rem;
            color: #bbb;
        }
        .welcome-card .icon { font-size: 3rem; margin-bottom: 0.5rem; }
        .welcome-card .title { font-size: 1.2rem; color: #888; }
        .welcome-card .hint { font-size: 0.85rem; margin-top: 0.5rem; color: #aaa; }

        /* File uploader in sidebar */
        section[data-testid="stSidebar"] .stFileUploader label {
            font-size: 0.8rem !important;
        }
    </style>
    """, unsafe_allow_html=True)
