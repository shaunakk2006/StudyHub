//this is the address where the FastAPI backend runs
//JS sends HTTP requests to this address
const API_URL = "http://127.0.0.1:8000";

//this function retrieves information from the backend and displays on dashboard
function loadDashboard() {
    //request the total study hours from FastAPI
    fetch(API_URL + "/study-statistics")
        .then(function(response) {
            //check whether the request was successful
            if (!response.ok) {
                throw new Error("Could not load statistics");
            }
            //convert the JSON response into JavaScript data
            return response.json();
        })
        .then(function(stats) {
            //display the total study hours on the dashboard
            document.getElementById("total-hours").textContent =
                stats.total_hours;
        })
        .catch(function(error) {

            //display any errors in the browser console
            console.error("Statistics error:", error);
        });

    //retrieve assignments with upcoming deadlines
    fetch(API_URL + "/assignments/upcoming")
        .then(function(response) {

            if (!response.ok) {
                throw new Error("Could not load upcoming assignments");
            }

            return response.json();
        })
        .then(function(assignments) {

            //count the assignments returned by the backend
            document.getElementById("upcoming-count").textContent =
                assignments.length;
        })
        .catch(function(error) {
            console.error("Upcoming assignments error:", error);
        });

    //get assignments whose deadlines have passed
    fetch(API_URL + "/assignments/overdue")
        .then(function(response) {

            if (!response.ok) {
                throw new Error("Could not load overdue assignments");
            }

            return response.json();
        })
        .then(function(assignments) {

            //display the number of overdue assignments
            document.getElementById("overdue-count").textContent =
                assignments.length;
        })
        .catch(function(error) {
            console.error("Overdue assignments error:", error);
        });

    // retrieve every assignment saved in the database
    fetch(API_URL + "/assignments")
        .then(function(response) {

            if (!response.ok) {
                throw new Error("Could not load assignments");
            }

            return response.json();
        })
        .then(function(assignments) {

            //pass the assignments to another function that displays them on the webpage
            displayAssignments(assignments);
        })
        .catch(function(error) {

            console.error("Assignments error:", error);

            //display an error message if assignments cannot load
            document.getElementById("assignment-list").textContent =
                "Could not load assignments.";
        });
}
//this function creates HTML elements for each assignment it also adds Complete, Edit and Delete buttons
function displayAssignments(assignments) {
    //find the assignment list in index.html
    const list = document.getElementById("assignment-list");

    //clear the existing list before displaying assignments
    list.innerHTML = "";
    //display a message if no assignments exist
    if (assignments.length === 0) {

        const item = document.createElement("li");
        item.className = "list-group-item";
        item.textContent = "No assignments added yet.";
        list.appendChild(item);
        return;
    }

    //loop through each assignment returned by FastAPI
    assignments.forEach(function(assignment) {

        //create a list item for the assignment
        const item = document.createElement("li");

        //apply Bootstrap styling to the list item
        item.className =
            "list-group-item d-flex justify-content-between align-items-center gap-3";

        //create a container for the assignment information
        const details = document.createElement("div");

        //display the assignment title in bold
        const title = document.createElement("strong");
        title.textContent = assignment.title;

        //display the module, deadline and priority
        const info = document.createElement("div");

        info.className = "text-muted small";

        info.textContent =
            assignment.module +
            " | Due: " + assignment.deadline +
            " | Priority: " + assignment.priority;

        //add the title and information to the container
        details.appendChild(title);
        details.appendChild(info);

        //show Completed if the assignment is finished
        if (assignment.completed) {

            const completed = document.createElement("span");

            completed.className = "badge bg-success ms-2";
            completed.textContent = "Completed";

            details.appendChild(completed);
        }
        //create a container to hold the buttons
        const buttons = document.createElement("div");

        buttons.className = "d-flex gap-2";

        //only show this button if the assignment is unfinished
        if (!assignment.completed) {

            const completeButton = document.createElement("button");
            completeButton.className = "btn btn-success btn-sm";
            completeButton.textContent = "Complete";

            //run completeAssignment when the button is clicked
            completeButton.addEventListener("click", function() {
                completeAssignment(assignment);
            });

            buttons.appendChild(completeButton);
        }

        const editButton = document.createElement("button");

        editButton.className = "btn btn-primary btn-sm";
        editButton.textContent = "Edit";

        //open the edit form when clicked
        editButton.addEventListener("click", function() {
            editAssignment(assignment);
        });

        buttons.appendChild(editButton);
        const deleteButton = document.createElement("button");

        deleteButton.className = "btn btn-danger btn-sm";
        deleteButton.textContent = "Delete";

        //delete the selected assignment when clicked
        deleteButton.addEventListener("click", function() {
            deleteAssignment(assignment.id);
        });

        buttons.appendChild(deleteButton);
        //add the assignment details and buttons to the list
        item.appendChild(details);
        item.appendChild(buttons);

        list.appendChild(item);
    });
}

//this code runs when the Add Assignment form is submitted
document.getElementById("assignment-form").addEventListener(
    "submit",
    function(event) {

        //prevent the browser from refreshing the page
        event.preventDefault();

        //collect the values entered into the form
        const assignment = {

            title: document.getElementById("title").value.trim(),

            module: document.getElementById("module").value.trim(),

            description: document.getElementById("description").value.trim(),

            deadline: document.getElementById("deadline").value,

            priority: document.getElementById("priority").value
        };

        //find the element used to display messages
        const message = document.getElementById("form-message");

        message.textContent = "Saving assignment...";

        //send the new assignment to the FastAPI backend
        fetch(API_URL + "/assignments", {

            method: "POST",

            //tell FastAPI that the request contains JSON data
            headers: {
                "Content-Type": "application/json"
            },

            //convert the JS into JSON so FastAPI can read it
            body: JSON.stringify(assignment)
        })
        .then(function(response) {

            if (!response.ok) {
                throw new Error("Failed to save assignment");
            }

            return response.json();
        })
        .then(function(data) {

            //display a success message
            message.textContent = "Assignment added successfully!";
            message.className = "mt-3 text-success";

            //clear the form after saving
            document.getElementById("assignment-form").reset();

            //refresh the dashboard to display the new assignment
            loadDashboard();
        })
        .catch(function(error) {

            console.error("Create assignment error:", error);

            message.textContent = "Could not save assignment.";
            message.className = "mt-3 text-danger";
        });
    }
);

//this function deletes an assignment using its ID
function deleteAssignment(assignmentId) {

    //ask the user to confirm before deleting
    const confirmed = confirm(
        "Are you sure you want to delete this assignment?"
    );

    //stop if the user selects Cancel
    if (!confirmed) {
        return;
    }

    //send the assignment ID to FastAPI for deletion

    fetch(API_URL + "/assignments/" + assignmentId, {
        method: "DELETE"
    })
    .then(function(response) {

        if (!response.ok) {
            throw new Error("Failed to delete assignment");
        }

        //reload assignments after successful deletion
        loadDashboard();

        alert("Assignment deleted successfully!");
    })
    .catch(function(error) {

        console.error("Delete error:", error);

        alert("Could not delete assignment.");
    });
}

//this function updates an assignment's completed status
function completeAssignment(assignment) {

    //copy the existing assignment information, change completed to true
    const updatedAssignment = {

        title: assignment.title,

        module: assignment.module,

        description: assignment.description || "",

        deadline: assignment.deadline,

        priority: assignment.priority,

        completed: true
    };

    //update the assignment in the MySQL database through FastAPI
    fetch(API_URL + "/assignments/" + assignment.id, {

        method: "PUT",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify(updatedAssignment)
    })
    .then(function(response) {

        if (!response.ok) {
            throw new Error("Failed to update assignment");
        }

        //refresh the dashboard to show the completed status
        loadDashboard();
    })
    .catch(function(error) {

        console.error("Complete assignment error:", error);

        alert("Could not mark assignment as completed.");
    });
}
//this function displays the edit form, it fills the form with the assignment's existing information
function editAssignment(assignment) {

    //make the hidden edit section visible
    document.getElementById("edit-section").style.display = "block";

    //store the ID of the assignment being edited
    document.getElementById("edit-id").value = assignment.id;

    //fill the form with the existing assignment values
    document.getElementById("edit-title").value = assignment.title;

    document.getElementById("edit-module").value = assignment.module;

    document.getElementById("edit-description").value =
        assignment.description || "";

    document.getElementById("edit-deadline").value = assignment.deadline;

    document.getElementById("edit-priority").value = assignment.priority;

    //store whether the assignment is already completed, this prevents editing from changing its completed status
    document.getElementById("edit-form").dataset.completed =
        assignment.completed ? "true" : "false";

    // Remove any previous edit messages.
    document.getElementById("edit-message").textContent = "";

    //scroll down to the edit form
    document.getElementById("edit-section").scrollIntoView({
        behavior: "smooth"
    });
}
//this code runs when the Save Changes button is clicked
document.getElementById("edit-form").addEventListener(
    "submit",
    function(event) {

        //prevent the webpage from refreshing
        event.preventDefault();

        //get the ID of the assignment being edited
        const assignmentId =
            document.getElementById("edit-id").value;

        //collect the updated information from the edit form
        const updatedAssignment = {

            title: document.getElementById("edit-title").value.trim(),

            module: document.getElementById("edit-module").value.trim(),

            description: document.getElementById("edit-description").value.trim(),

            deadline: document.getElementById("edit-deadline").value,

            priority: document.getElementById("edit-priority").value,

            //keep the existing completed status
            completed:
                document.getElementById("edit-form").dataset.completed === "true"
        };

        const message = document.getElementById("edit-message");

        message.textContent = "Saving changes...";
        //send the updated assignment to FastAPI
        fetch(API_URL + "/assignments/" + assignmentId, {

            method: "PUT",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(updatedAssignment)
        })
        .then(function(response) {

            if (!response.ok) {
                throw new Error("Could not update assignment");
            }

            return response.json();
        })
        .then(function(data) {

            //notify the user that the update was successful
            alert("Assignment updated successfully!");

            //hide the edit form
            document.getElementById("edit-section").style.display = "none";

            //clear the form
            document.getElementById("edit-form").reset();

            //reload the dashboard with the updated assignment
            loadDashboard();
        })
        .catch(function(error) {

            console.error("Edit error:", error);

            message.textContent = "Could not update assignment.";
        });
    }
);

//this code runs when the Cancel button is clicked
document.getElementById("cancel-edit").addEventListener(
    "click",
    function() {

        //hde the edit form
        document.getElementById("edit-section").style.display = "none";

        //clear the form fields
        document.getElementById("edit-form").reset();

        //remove any previous messages
        document.getElementById("edit-message").textContent = "";
    }
);
//this code runs when a user records a study session

document.getElementById("study-form").addEventListener(
    "submit",
    function(event) {

        //prevent the browser from refreshing
        event.preventDefault();

        //collect the study session information from the form
        const studySession = {

            module: document.getElementById("study-module").value.trim(),

            study_date: document.getElementById("study-date").value,

            //convert the duration into a number
            duration: Number(
                document.getElementById("study-duration").value
            )
        };

        const message = document.getElementById("study-message");

        message.textContent = "Saving study session...";
        message.className = "mt-3 text-secondary";

        //sned the study session to FastAPI
        fetch(API_URL + "/study-sessions", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(studySession)
        })
        .then(function(response) {

            if (!response.ok) {
                throw new Error("Could not save study session");
            }

            return response.json();
        })
        .then(function(data) {

            //display a success message
            message.textContent = "Study session saved successfully!";
            message.className = "mt-3 text-success";

            //clear the study session form
            document.getElementById("study-form").reset();

            //update the dashboard statistics
            loadDashboard();

            //update the chart with the new study session
            loadStudyChart();
        })
        .catch(function(error) {

            console.error("Study session error:", error);

            message.textContent = "Could not save study session.";
            message.className = "mt-3 text-danger";
        });
    }
);
//Chart.js is used to display the total study hours recorded for each module in a bar chart
let studyChart = null;
function loadStudyChart() {
    //retrieve all recorded study sessions from FastAPI
    fetch(API_URL + "/study-sessions")
        .then(function(response) {

            if (!response.ok) {
                throw new Error("Could not load study sessions");
            }

            return response.json();
        })
        .then(function(sessions) {

            const message = document.getElementById("chart-message");
            const moduleMinutes = {};
            //loop through every recorded study session
            sessions.forEach(function(session) {

                //get the module name
                const module = session.module;
                // start the module total at zero if it is new
                if (!moduleMinutes[module]) {
                    moduleMinutes[module] = 0;
                }

                //add the session duration to the module total
                moduleMinutes[module] += session.duration;
            });


            //get the names of all modules
            const modules = Object.keys(moduleMinutes);

            // convert study minutes into hours
            // toFixed(2) rounds the result to two decimal places
            const hours = modules.map(function(module) {

                return Number(
                    (moduleMinutes[module] / 60).toFixed(2)
                );
            });
            //destroy the existing chart before creating a new one
            if (studyChart !== null) {
                studyChart.destroy();
                studyChart = null;
            }
            //display a message if no study sessions exist
            if (modules.length === 0) {

                message.textContent =
                    "No study sessions recorded yet.";

                return;
            }
            message.textContent = "";

            //find the canvas in index.html
            const chartCanvas = document.getElementById("study-chart");

            //Chart.js draws the graph using the module names and study hours 
            studyChart = new Chart(chartCanvas, {
                //display the information as a bar chart
                type: "bar",
                data: {
                    //display module names horizontally
                    labels: modules,

                    //define the information displayed by the bars
                    datasets: [{
                        //name displayed in the chart legend
                        label: "Study Hours",
                        //study hours for each module
                        data: hours,

                        //use the four StudyHub theme colours
                        backgroundColor: [
                            "#6610F2", 
                            "#F17105", 
                            "#E6C229", 
                            "#D11149"  
                        ],

                        //give the bars slightly rounded corners
                        borderRadius: 6
                    }]
                },

                options: {

                    //allow the chart to adjust to screen size
                    responsive: true,

                    //use the height set in index.html
                    maintainAspectRatio: false,
                    scales: {
                        y: {
                            beginAtZero: true,
                            title: {
                                display: true,
                                text: "Hours"
                            }
                        }
                    }
                }
            });
        })
        .catch(function(error) {

            //display errors in the browser console
            console.error("Chart error:", error);

            //show an error message on the webpage
            document.getElementById("chart-message").textContent =
                "Could not load study chart.";
        });
}

//load assignment information and dashboard statistic
loadDashboard();

//load the study time bar chart
loadStudyChart();
