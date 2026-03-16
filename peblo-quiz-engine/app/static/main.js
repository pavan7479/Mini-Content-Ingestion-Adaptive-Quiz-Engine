document.addEventListener('DOMContentLoaded', () => {

    // --- State Management ---
    const State = {
        sourceId: null,
        studentId: "1", // Hardcoded per user request
        totalRequestedQuestions: 5,
        currentQuestionCount: 0,
        correctAnswers: 0,
        wrongAnswers: 0,
        currentQuestionData: null
    };

    // --- UI Elements ---
    const sections = {
        upload: document.getElementById('uploadSection'),
        generate: document.getElementById('generateSection'),
        quiz: document.getElementById('quizSection'),
        scorecard: document.getElementById('scorecardSection')
    };

    const navButtons = [
        document.getElementById('navUpload'),
        document.getElementById('navGenerate'),
        document.getElementById('navQuiz'),
        document.getElementById('navUploadMobile'),
        document.getElementById('navGenerateMobile'),
        document.getElementById('navQuizMobile')
    ];

    // --- Navigation System ---
    function showSection(sectionName) {
        // Hide all sections logically
        Object.values(sections).forEach(s => {
            if (s) {
                s.classList.add('hidden');
                s.classList.remove('block', 'flex', 'animate-slide-up');
            }
        });

        // Deactivate all nav styling
        navButtons.forEach(b => {
             if (b) {
                b.classList.remove('bg-indigo-50', 'text-indigo-700', 'text-indigo-600');
                if(b.classList.contains('nav-item')) b.classList.add('text-slate-500');
             }
        });

        // Show target section safely
        const target = sections[sectionName];
        if (target) {
            target.classList.remove('hidden');
            if (sectionName === 'quiz' || sectionName === 'generate' || sectionName === 'scorecard') {
                target.classList.add('flex', 'animate-slide-up');
            } else {
                target.classList.add('block', 'animate-slide-up');
            }
        }

        // Activate relevant target nav buttons
        navButtons.forEach(b => {
             if (b && b.id.toLowerCase().includes(sectionName)) {
                 if(b.classList.contains('nav-item')) {
                    b.classList.add('bg-indigo-50', 'text-indigo-700');
                 } else {
                    b.classList.add('text-indigo-600'); 
                 }
                 b.classList.remove('text-slate-500', 'text-slate-400');
             }
        });
    }

    // Attach Nav Click Events Securely
    const attachNav = (baseId, target) => {
        const desk = document.getElementById(baseId);
        const mob = document.getElementById(baseId + 'Mobile');
        
        const handler = () => {
            if(target !== 'upload' && !State.sourceId) {
                alert("Please complete knowledge ingestion (Upload) first.");
                showSection('upload');
                return;
            }
            if(target === 'quiz') {
                startQuizSession();
            } else {
                showSection(target);
            }
        };

        if(desk) desk.addEventListener('click', handler);
        if(mob) mob.addEventListener('click', handler);
    };

    attachNav('navUpload', 'upload');
    attachNav('navGenerate', 'generate');
    attachNav('navQuiz', 'quiz');


    // --- 1. Upload Flow ---
    const uploadForm = document.getElementById('uploadForm');
    const fileInput = document.getElementById('fileInput');
    const dropZone = document.getElementById('dropZone');
    const fileNameDisplay = document.getElementById('fileNameDisplay');
    const fileSuccessOverlay = document.getElementById('fileSuccessOverlay');
    const removeFileBtn = document.getElementById('removeFileBtn');
    
    // File validation and UI update
    const handleFiles = (files) => {
        if (!files || files.length === 0) return;
        const file = files[0];
        
        // Populate the actual input explicitly to guarantee form submission grabs it
        const dataTransfer = new DataTransfer();
        dataTransfer.items.add(file);
        fileInput.files = dataTransfer.files;

        fileNameDisplay.textContent = file.name;
        fileSuccessOverlay.classList.remove('hidden');
        fileSuccessOverlay.classList.add('flex');
    };

    // Correct Drag & Drop Event Handlers
    if (dropZone && fileInput) {
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, preventDefaults, false);
            document.body.addEventListener(eventName, preventDefaults, false);
        });

        function preventDefaults(e) {
            e.preventDefault();
            e.stopPropagation();
        }

        ['dragenter', 'dragover'].forEach(eventName => {
            dropZone.addEventListener(eventName, () => dropZone.classList.add('dragover'), false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, () => dropZone.classList.remove('dragover'), false);
        });

        dropZone.addEventListener('drop', (e) => {
            const dt = e.dataTransfer;
            const files = dt.files;
            handleFiles(files);
        }, false);

        fileInput.addEventListener('change', (e) => handleFiles(e.target.files));
        
        if (removeFileBtn) {
            removeFileBtn.addEventListener('click', (e) => {
                e.preventDefault();
                e.stopPropagation(); // prevent opening file dialog again
                fileInput.value = ''; // clear
                fileSuccessOverlay.classList.remove('flex');
                fileSuccessOverlay.classList.add('hidden');
            });
        }

        // Form Submission
        uploadForm.addEventListener('submit', async (e) => {
            e.preventDefault();

            if (fileInput.files.length === 0) {
                 alert("Please select a file to upload.");
                 return;
            }

            State.totalRequestedQuestions = parseInt(document.getElementById('numQuestions').value) || 5;

            const uploadBtn = document.getElementById('uploadBtn');
            const statusDiv = document.getElementById('uploadStatus');
            const statusTitle = document.getElementById('uploadStatusTitle');
            const statusMessage = document.getElementById('uploadStatusMessage');

            // Set UI to loading state
            uploadBtn.disabled = true;
            const oldHtml = uploadBtn.innerHTML;
            uploadBtn.innerHTML = `Uploading... <i data-lucide="loader-2" class="w-4 h-4 ml-2 animate-spin-slow"></i>`;
            lucide.createIcons(); // refresh icon
            
            statusDiv.classList.add('hidden');

            const formData = new FormData();
            formData.append('file', fileInput.files[0]);

            try {
                const response = await fetch('/api/ingest', {
                    method: 'POST',
                    body: formData
                });
                const data = await response.json();

                if (response.ok) {
                    State.sourceId = data.data.source_id;
                    
                    statusDiv.classList.remove('hidden', 'bg-red-50', 'border-red-200');
                    statusDiv.classList.add('bg-emerald-50', 'border-emerald-200');
                    statusTitle.className = "text-sm font-medium text-emerald-800";
                    statusTitle.textContent = "Upload Successful";
                    statusMessage.className = "text-sm text-emerald-700";
                    statusMessage.textContent = "Data ingested. Forwarding to processing pipeline.";
                    
                    setTimeout(() => triggerGeneration(), 1000);
                } else {
                    throw new Error(data.detail || 'Ingestion API error');
                }
            } catch (err) {
                console.error("Ingestion error:", err);
                statusDiv.classList.remove('hidden', 'bg-emerald-50', 'border-emerald-200');
                statusDiv.classList.add('bg-red-50', 'border-red-200');
                statusTitle.className = "text-sm font-medium text-red-800";
                statusTitle.textContent = "System Error";
                statusMessage.className = "text-sm text-red-700";
                statusMessage.textContent = `CRITICAL: ${err.message}. Check server logs for details.`;
            } finally {
                uploadBtn.disabled = false;
                uploadBtn.innerHTML = oldHtml;
            }
        });
    }

    // --- 2. Generate Flow ---
    const generateProgressBar = document.getElementById('generateProgressBar');
    const generateProgressText = document.getElementById('generateProgressText');
    const generateSuccess = document.getElementById('generateSuccess');
    const startQuizNowBtn = document.getElementById('startQuizNowBtn');

    async function triggerGeneration() {
        showSection('generate');
        
        generateProgressBar.style.width = "15%";
        generateProgressText.textContent = "INITIALIZING LANGUAGE MODEL...";
        generateSuccess.classList.add('hidden');

        try {
            // Smooth fake continuous progress bar while awaiting backend
            let progress = 15;
            const msgs = ["PARSING SEMANTICS...", "GENERATING ASSERTIONS...", "FINALIZING INTEGRATION..."];
            let msgIdx = 0;

            const interval = setInterval(() => {
                if(progress < 95) {
                    progress += 10;
                    generateProgressBar.style.width = `${progress}%`;
                    
                    if(progress % 20 === 0 && msgIdx < msgs.length) {
                        generateProgressText.textContent = msgs[msgIdx];
                        msgIdx++;
                    }
                }
            }, 1000);

            const response = await fetch('/api/generate-quiz', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ source_id: State.sourceId })
            });

            clearInterval(interval);
            const data = await response.json();

            if (response.ok) {
                generateProgressBar.style.width = "100%";
                generateProgressText.textContent = "SYSTEM READY / COMPLETE";
                
                setTimeout(() => {
                    generateSuccess.classList.remove('hidden');
                    generateSuccess.classList.add('animate-slide-up');
                }, 400);
            } else {
                throw new Error(data.detail || 'Generation failed');
            }

        } catch (err) {
            alert("Error in processing pipeline: " + err.message);
            showSection('upload');
        }
    }

    if (startQuizNowBtn) {
        startQuizNowBtn.addEventListener('click', () => startQuizSession());
    }

    // --- 3. Interactive Quiz Flow ---
    const nextQuestionBtn = document.getElementById('nextQuestionBtn');
    if (nextQuestionBtn) {
        nextQuestionBtn.addEventListener('click', loadNextQuestion);
    }

    function startQuizSession() {
        State.currentQuestionCount = 0;
        State.correctAnswers = 0;
        State.wrongAnswers = 0;
        
        document.getElementById('totalQuestionsNum').textContent = State.totalRequestedQuestions;
        showSection('quiz');
        loadNextQuestion();
    }

    async function loadNextQuestion() {
        if (State.currentQuestionCount >= State.totalRequestedQuestions) {
            showScorecard();
            return;
        }

        const questionText = document.getElementById('questionText');
        const optionsContainer = document.getElementById('optionsContainer');
        const nextBtn = document.getElementById('nextQuestionBtn');
        const feedbackContainer = document.getElementById('feedbackContainer');

        questionText.textContent = "Awaiting upstream data...";
        questionText.classList.add('animate-pulse');
        
        optionsContainer.innerHTML = "";
        feedbackContainer.classList.add('hidden');

        document.getElementById('currentQuestionNum').textContent = State.currentQuestionCount + 1;

        try {
            const response = await fetch('/api/quiz', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    student_id: State.studentId,
                    source_id: State.sourceId
                })
            });

            const data = await response.json();
            questionText.classList.remove('animate-pulse');

            if (response.ok && data.questions && data.questions.length > 0) {
                State.currentQuestionData = data.questions[0];
                renderQuestion(State.currentQuestionData);
            } else if (response.ok) {
                questionText.textContent = "Assessment pool depleted.";
                setTimeout(showScorecard, 1500);
            } else {
                throw new Error('Failed to retrieve element.');
            }

        } catch (err) {
            questionText.classList.remove('animate-pulse');
            questionText.textContent = "Network topology error. Retry interface unavailable.";
        }
    }

    function renderQuestion(q) {
        document.getElementById('questionText').textContent = q.question;
        
        const badge = document.getElementById('difficultyBadge');
        const dot = document.getElementById('difficultyIndicatorIndicator');
        badge.textContent = q.difficulty;
        
        if (q.difficulty === 'easy') { dot.className = "h-2 w-2 rounded-full bg-emerald-500 shadow-[0_0_8px_rgba(16,185,129,0.6)]"; }
        else if(q.difficulty === 'medium') { dot.className = "h-2 w-2 rounded-full bg-amber-500 shadow-[0_0_8px_rgba(245,158,11,0.6)]"; }
        else { dot.className = "h-2 w-2 rounded-full bg-rose-500 shadow-[0_0_8px_rgba(225,29,72,0.6)]"; }

        const optionsContainer = document.getElementById('optionsContainer');
        optionsContainer.innerHTML = '';

        const createButton = (opt) => {
            const btn = document.createElement('button');
            btn.className = "w-full text-left px-5 py-4 bg-white border border-slate-200 rounded-lg shadow-sm hover:border-indigo-300 hover:ring-1 hover:ring-indigo-300 focus:outline-none transition-all duration-150 text-base font-medium text-slate-700 flex items-center";
            btn.innerHTML = `<div class="h-4 w-4 rounded-full border border-slate-300 mr-4 flex-shrink-0"></div> <span>${opt}</span>`;
            return btn;
        };

        if (q.type === 'mcq' && q.options) {
            const shuffledOptions = [...q.options].sort(() => Math.random() - 0.5);
            shuffledOptions.forEach(opt => {
                const btn = createButton(opt);
                btn.onclick = () => submitAnswer(opt, btn);
                optionsContainer.appendChild(btn);
            });
        } else if (q.type === 'true_false') {
            ['True', 'False'].forEach(opt => {
                const btn = createButton(opt);
                btn.onclick = () => submitAnswer(opt, btn);
                optionsContainer.appendChild(btn);
            });
        } else {
            // Fill in the blank
            const inputContainer = document.createElement('div');
            const input = document.createElement('input');
            input.type = "text";
            input.className = "input-field text-base h-12 mb-3";
            input.placeholder = "Enter response...";
            
            const submitInlineBtn = document.createElement('button');
            submitInlineBtn.className = "btn-secondary w-full";
            submitInlineBtn.textContent = "Submit Response";
            
            submitInlineBtn.onclick = () => {
                if(input.value.trim()) submitAnswer(input.value.trim(), submitInlineBtn);
            };

            input.onkeypress = (e) => {
                if (e.key === 'Enter' && input.value.trim()) {
                    submitAnswer(input.value.trim(), submitInlineBtn);
                }
            };
            
            optionsContainer.appendChild(input);
            optionsContainer.appendChild(submitInlineBtn);
            setTimeout(() => input.focus(), 50);
        }
    }

    async function submitAnswer(selectedAnswer, clickedBtn) {
        State.currentQuestionCount++;

        const optionsContainer = document.getElementById('optionsContainer');
        const inputs = optionsContainer.querySelectorAll('button, input');
        inputs.forEach(el => el.disabled = true);

        if (clickedBtn && clickedBtn.tagName === 'BUTTON') {
             // Visual selection state
             clickedBtn.classList.replace('bg-white', 'bg-indigo-50');
             clickedBtn.classList.replace('border-slate-200', 'border-indigo-500');
             const circleDiv = clickedBtn.querySelector('.h-4.w-4');
             if (circleDiv) {
                 circleDiv.classList.add('bg-indigo-500', 'border-indigo-500');
             }
        }

        try {
            const response = await fetch('/api/submit-answer', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    student_id: State.studentId,
                    question_id: State.currentQuestionData.question_id,
                    selected_answer: selectedAnswer
                })
            });

            const data = await response.json();
            if (response.ok) {
                if (data.correct) State.correctAnswers++;
                else State.wrongAnswers++;
                showFeedback(data, selectedAnswer);
            } else {
                inputs.forEach(el => el.disabled = false);
            }
        } catch (err) {
            inputs.forEach(el => el.disabled = false);
        }
    }

    function showFeedback(resultData, selectedAnswer) {
        const feedbackContainer = document.getElementById('feedbackContainer');
        const title = document.getElementById('feedbackTitle');
        const message = document.getElementById('feedbackMessage');
        const nextBtn = document.getElementById('nextQuestionBtn');

        feedbackContainer.className = "mt-6 p-5 rounded-lg border flex flex-col items-center animate-slide-up";
        
        if (resultData.correct) {
            feedbackContainer.classList.add('bg-emerald-50', 'border-emerald-200');
            title.className = "text-md font-bold text-emerald-800 mb-1";
            title.innerHTML = `<i data-lucide="check-circle" class="w-5 h-5 inline-block -mt-1 mr-1"></i> System Validation: Correct`;
            message.className = "text-emerald-700 text-sm mb-4";
            message.textContent = `Performance matrix updated. Escalating difficulty curve.`;
        } else {
            feedbackContainer.classList.add('bg-rose-50', 'border-rose-200');
            title.className = "text-md font-bold text-rose-800 mb-1";
            title.innerHTML = `<i data-lucide="x-circle" class="w-5 h-5 inline-block -mt-1 mr-1"></i> System Validation: Incorrect`;
            message.className = "text-rose-700 text-sm mb-4";
            message.innerHTML = `Identified variance. Optimal baseline response: <strong class="font-bold underline">${resultData.correct_answer}</strong>.`;
        }
        
        lucide.createIcons();
        feedbackContainer.classList.remove('hidden');
        
        if (State.currentQuestionCount >= State.totalRequestedQuestions) {
            nextBtn.textContent = "Compile Architecture Report";
        } else {
            nextBtn.textContent = "Proceed to Next Scenario";
        }
    }

    // --- 4. Scorecard Flow ---
    const playAgainBtn = document.getElementById('playAgainBtn');
    if (playAgainBtn) {
        playAgainBtn.addEventListener('click', () => {
            showSection('upload');
        });
    }

    function showScorecard() {
        showSection('scorecard');
        document.getElementById('finalCorrect').textContent = State.correctAnswers;
        
        const total = State.correctAnswers + State.wrongAnswers;
        const percentage = total > 0 ? Math.round((State.correctAnswers / total) * 100) : 0;
        document.getElementById('finalScore').textContent = percentage;
    }
});
