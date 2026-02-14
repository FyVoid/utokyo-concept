import gradio
import random

from .data import DATABASE

class WebUI:
    def __init__(self):
        self.css = """
            .container { max-width: 800px !important; margin: auto !important; padding-top: 2rem !important; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif !important; }
            .header-title { text-align: center; margin-bottom: 1.5rem !important; font-size: 1.8rem !important; }
            
            /* Combined display styling */
            .concept-section { text-align: center; margin-bottom: 2rem !important; }
            .concept-text { display: inline-block; font-size: 2.2rem !important; font-weight: 700 !important; color: #1a202c; line-height: 1.2 !important; margin-right: 12px !important; }
            .source-tag { display: inline-block; font-size: 0.9rem !important; color: #718096; font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace !important; background-color: #edf2f7; padding: 2px 10px; border-radius: 15px; vertical-align: middle; }
            
            .input-area textarea { font-size: 1.1rem !important; line-height: 1.6 !important; }
            .explanation-card { background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 20px !important; margin-top: 20px !important; }
            .explanation-card p { font-size: 1.1rem !important; line-height: 1.6 !important; color: #2d3748; }
            """
            
        self.gr_root = gradio.Blocks(css=self.css, title="UTokyo CI Concepts", theme=gradio.themes.Soft())
        
        self._setup()
        
    def _setup(self):
        with self.gr_root:
            with gradio.Column(elem_classes=["container"]):
                gradio.Markdown("# 🎓 UTokyo CI Concepts", elem_classes=["header-title"])
                
                # --- Filter & Selection Panel (Hidden by default) ---
                with gradio.Accordion("⚙️ Filters & Navigation", open=False):
                    with gradio.Row():
                        self.source_filter = gradio.Dropdown(
                            choices=["All"] + DATABASE.get_unique_sources(),
                            value="All",
                            label="Filter by Source",
                            scale=1
                        )
                        self.status_filter = gradio.Radio(
                            choices=["All", "Unsolved", "Solved"],
                            value="Unsolved",
                            label="Filter by Status",
                            scale=1
                        )
                    
                    with gradio.Row():
                        self.concept_selector = gradio.Dropdown(
                            choices=DATABASE.get_filtered_names(status_filter="Unsolved"),
                            label="Jump to Concept",
                            interactive=True,
                            scale=4
                        )
                        self.load_btn = gradio.Button("Go", scale=1, variant="secondary")

                # --- Main Content Area ---
                
                # Initialize data using current filter defaults
                initial_word, initial_explanation, initial_source = self.get_new_word(
                    source_filter=self.source_filter.value, status_filter=self.status_filter.value
                )
                
                # Concept Display (Merged)
                self.main_display = gradio.Markdown(
                    value=self._format_concept_html(initial_word, initial_source),
                    elem_classes=["concept-section"]
                )
                
                # Input Area
                self.user_input = gradio.Textbox(
                    label="My Understanding", 
                    placeholder="Type your explanation here to check your knowledge...", 
                    lines=4,
                    elem_classes=["input-area"],
                    interactive=True
                )
                
                self.check_btn = gradio.Button("Check Answer", variant="primary", size="lg")

                # --- Answer & Actions Area ---
                with gradio.Group(visible=False) as self.answer_group:
                    with gradio.Column(elem_classes=["explanation-card"]):
                        gradio.Markdown("### 💡 Explanation")
                        self.explanation_display = gradio.Markdown(
                            value=initial_explanation
                        )
                    
                    with gradio.Row(elem_id="action-buttons"):
                        self.mark_solved_btn = gradio.Button("✅ Mark as Mastered", variant="primary", scale=1)
                        self.next_btn = gradio.Button("Next Concept ➡️", variant="secondary", scale=1)

            # --- State ---
            self.current_word_state = gradio.State(value=initial_word)

            # --- Event Handlers ---
            
            # Filter Change
            def update_concept_list(source, status):
                new_choices = DATABASE.get_filtered_names(source_filter=source, status_filter=status)
                return gradio.update(choices=new_choices, value=None)

            self.source_filter.change(
                fn=update_concept_list,
                inputs=[self.source_filter, self.status_filter],
                outputs=self.concept_selector
            )
            self.status_filter.change(
                fn=update_concept_list,
                inputs=[self.source_filter, self.status_filter],
                outputs=self.concept_selector
            )
            
            # Load Selected
            self.load_btn.click(
                fn=self._handle_load_specific,
                inputs=[self.concept_selector, self.source_filter, self.status_filter],
                outputs=[
                    self.main_display, self.explanation_display, 
                    self.current_word_state, self.user_input, self.answer_group,
                    self.source_filter, self.status_filter
                ]
            )
            
            # Check Answer
            self.check_btn.click(
                fn=lambda: gradio.update(visible=True), 
                outputs=self.answer_group
            )
            
            # Actions
            self.next_btn.click(
                fn=self._handle_next,
                inputs=[self.source_filter, self.status_filter], # Pass current filters
                outputs=[
                    self.main_display, self.explanation_display, 
                    self.current_word_state, self.user_input, self.answer_group,
                    self.source_filter, self.status_filter
                ]
            )

            self.mark_solved_btn.click(
                fn=self._handle_solved,
                inputs=self.current_word_state,
            ).then(
                fn=self._handle_next,
                inputs=[self.source_filter, self.status_filter],
                outputs=[
                    self.main_display, self.explanation_display, 
                    self.current_word_state, self.user_input, self.answer_group,
                    self.source_filter, self.status_filter
                ]
            )

    def _format_concept_html(self, word, source):
        if word is None: 
            return "<div class='concept-text'>Error</div>"
        return f"""
        <div class="concept-section">
            <span class="concept-text">{word}</span>
            <span class="source-tag">{source}</span>
        </div>
        """

    def get_new_word(self, source_filter="All", status_filter="Unsolved"):
        try:
            # Using filtered list to pick a random one
            concepts = DATABASE.get_filtered_names(source_filter=source_filter, status_filter=status_filter)
            if not concepts:
                return "No Concepts Found", "Try changing filters or generating more data.", "System"
            
            import random
            new_word = random.choice(concepts)
            
            return self._get_concept_data(new_word)
        except Exception as e:
            return "Error", f"System Error: {str(e)}", "System"

    def _get_concept_data(self, word):
        try:
            explanation = DATABASE.get_explanation(word)
            source = DATABASE.get_source(word)
            return word, explanation, source
        except Exception as e:
             return word, f"Error: {e}", "System"

    def _handle_load_specific(self, selected_word, source_filter, status_filter):
        if not selected_word:
            return (
                gradio.update(), gradio.update(), gradio.update(), gradio.update(), gradio.update(),
                gradio.update(value=source_filter), gradio.update(value=status_filter)
            )
        word, explanation, source = self._get_concept_data(selected_word)
        return self._format_outputs(word, explanation, source, source_filter, status_filter)

    def _handle_next(self, source_filter, status_filter):
        # Pass filters to get_new_word
        word, explanation, source = self.get_new_word(source_filter=source_filter, status_filter=status_filter)
        return self._format_outputs(word, explanation, source, source_filter, status_filter)

    def _format_outputs(self, word, explanation, source, source_filter_value, status_filter_value):
        # Ensure return types conform strictly to what Gradio expects for visibility updates etc
        return (
            self._format_concept_html(word, source),  # main_display
            explanation,                # explanation_display
            word,                       # current_word_state
            "",                         # user_input reset
            gradio.update(visible=False), # answer_group hide
            gradio.update(value=source_filter_value), # preserve source_filter
            gradio.update(value=status_filter_value)  # preserve status_filter
        )

    def _handle_solved(self, word: str):
        if word and word != "Error" and word != "No Concepts Found":
            DATABASE.mark_solved(word, True)
            DATABASE.save()
            gradio.Info(f"🎉 Mastered '{word}'!")

    def launch(self):
        self.gr_root.launch(
            server_name="0.0.0.0",  # 监听所有网络接口
            server_port=10129,        # 指定端口号
            share=False              # 不使用gradio临时分享链接
            )
        
if __name__ == "__main__":
    ui = WebUI()
    ui.launch()
