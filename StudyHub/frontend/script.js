//connect the frontend to the deployed backend
const API_URL = "https://studyhub-b9ws.onrender.com";
//store the study chart
let studyChart = null;
//store the completed status of an assignment
let assignmentCompleted = false;

//check if a request was successful
function checkResponse(response) {
    if (!response.ok) {
        throw new Error("Request failed");
    }

    return response.json();
}

//display an error if a request fails
function showError(error) {
    console.error(error);
    alert("Something went wrong. Please try again.");
}

//retrieve the dashboard statistics
function loadDashboard() {
    //retrieve total study hours
    fetch(API_URL + "/study-statistics")
        .then(checkResponse)
        .then(function(data) {
            document.getElementById("total-hours").textContent = data.total_hours;
        })
        .catch(showError);
    //retrieve upcoming assignments
    fetch(API_URL + "/assignments/upcoming")
        .then(checkResponse)
        .then(function(data) {
            document.getElementById("upcoming-count").textContent = data.length;
        })
        .catch(showError);
    //retrieve overdue assignments
    fetch(API_URL + "/assignments/overdue")
        .then(checkResponse)
        .then(function(data) {
            document.getElementById("overdue-count").textContent = data.length;
        })
        .catch(showError);

    //retrieve all assignments
    fetch(API_URL + "/assignments")
        .then(checkResponse)
        .then(displayAssignments)
        .catch(showError);
}

//create a button
function createButton(text, colour, action) {

    //create a new html button
    const button = document.createElement("button");
    //set the button text and bootstrap styling
    button.textContent = text;
    button.className = "btn btn-sm " + colour;
    //run the action when the button is clicked
    button.addEventListener("click", action);

    return button;
}

//display all assignments
function displayAssignments(assignments) {

    //get the assignment list
    const list = document.getElementById("assignment-list");
    //clear the existing list
    list.textContent = "";

    //display a message if there are no assignments
    if (assignments.length === 0) {
        const item = document.createElement("li");
        item.className = "list-group-item";
        item.textContent = ("No assignments added yet.");
        list.appendChild(item);
        return;
    }

    //loop through each assignment
    for (const assignment of assignments) {

        //create a list item
        const item = document.createElement("li");
        item.className = "list-group-item d-flex justify-content-between align-items-center gap-3";

        //create a section for assignment details
        const details = document.createElement("div");

        //display the assignment title
        const title = document.createElement("strong");
        title.textContent = assignment.title;
        details.appendChild(title);

        //display the assignment information
        const info = document.createElement("div");
        info.className = "text-muted small";

        info.textContent = (
            assignment.module +
            " | Due: " + assignment.deadline +
            " | Priority: " + assignment.priority
        );

        details.appendChild(info);

        //display completed if the assignment is finished
        if (assignment.completed) {
            const status = document.createElement("span");
            status.className = "badge bg-success";
            status.textContent = ("Completed");
            details.appendChild(status);
        }

        //create a section for the buttons
        const buttons = document.createElement("div");
        buttons.className = "d-flex gap-2";

        //display the complete button for unfinished assignments
        if (!assignment.completed) {
            const completeButton = createButton(
                "Complete",
                "btn-success",
                function() {
                    completeAssignment(assignment);
                }
            );

            buttons.appendChild(completeButton);
        }

        //create the edit button
        const editButton = createButton(
            "Edit",
            "btn-primary",
            function() {
                editAssignment(assignment);
            }
        );

        buttons.appendChild(editButton);

        //create the delete button
        const deleteButton = createButton(
            "Delete",
            "btn-danger",
            function() {
                deleteAssignment(assignment.id);
            }
        );

        buttons.appendChild(deleteButton);

        //add the details and buttons to the list item
        item.appendChild(details);
        item.appendChild(buttons);

        //add the assignment to the website
        list.appendChild(item);
    }
}

//add a new assignment
document.getElementById("assignment-form").addEventListener("submit", function(event) {

    //prevent the page from refreshing
    event.preventDefault();

    //get the information entered by the user
    const assignment = {
        title: document.getElementById("title").value.trim(),
        module: document.getElementById("module").value.trim(),
        description: document.getElementById("description").value.trim(),
        deadline: document.getElementById("deadline").value,
        priority: document.getElementById("priority").value
    };

    //send the assignment to the backend
    fetch(API_URL + "/assignments", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(assignment)
    })
    .then(checkResponse)
    .then(function() {

        //display a success message
        document.getElementById("form-message").textContent =
            ("Assignment added successfully!");
        //clear the form
        document.getElementById("assignment-form").reset();
        //refresh the dashboard
        loadDashboard();
    })
    .catch(showError);
});

//delete an assignment
function deleteAssignment(id) {

    //ask the user to confirm the deletion
    if (!confirm("Are you sure you want to delete this assignment?")) {
        return;
    }

    //send a delete request to the backend
    fetch(API_URL + "/assignments/" + id, {
        method: "DELETE"
    })
    .then(checkResponse)
    .then(function() {

        //refresh the dashboard
        loadDashboard();
    })
    .catch(showError);
}


//send updated assignment information to the backend
function updateAssignment(id, assignment) {

    //send a put request
    return fetch(API_URL + "/assignments/" + id, {
        method: "PUT",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(assignment)
    })
    .then(checkResponse);
}

//mark an assignment as completed
function completeAssignment(assignment) {

    //change the completed status
    assignment.completed = true;
    //save the updated assignment
    updateAssignment(assignment.id, assignment)
        .then(function() {
            //refresh the dashboard
            loadDashboard();
        })
        .catch(showError);
}

//display the edit form
function editAssignment(assignment) {
    //make the edit section visible
    document.getElementById("edit-section").style.display = "block";

    //fill the form with the existing assignment information
    document.getElementById("edit-id").value = assignment.id;
    document.getElementById("edit-title").value = assignment.title;
    document.getElementById("edit-module").value = assignment.module;
    document.getElementById("edit-description").value = assignment.description || "";
    document.getElementById("edit-deadline").value = assignment.deadline;
    document.getElementById("edit-priority").value = assignment.priority;

    //keep the existing completed status
    assignmentCompleted = assignment.completed;
    //scroll to the edit form
    document.getElementById("edit-section").scrollIntoView();
}

//save the updated assignment
document.getElementById("edit-form").addEventListener("submit", function(event) {
    //prevent the page from refreshing
    event.preventDefault();
    //get the assignment id
    const id = document.getElementById("edit-id").value;
    //get the updated assignment information
    const assignment = {
        title: document.getElementById("edit-title").value.trim(),
        module: document.getElementById("edit-module").value.trim(),
        description: document.getElementById("edit-description").value.trim(),
        deadline: document.getElementById("edit-deadline").value,
        priority: document.getElementById("edit-priority").value,
        completed: assignmentCompleted
    };

    //save the updated assignment
    updateAssignment(id, assignment)
        .then(function() {
            //close the edit form
            closeEditForm();
            //refresh the dashboard
            loadDashboard();
        })
        .catch(showError);
});

//close and clear the edit form
function closeEditForm() {
    //hide the edit section
    document.getElementById("edit-section").style.display = "none";
    //clear the form
    document.getElementById("edit-form").reset();
}

//close the edit form when cancel is clicked
document.getElementById("cancel-edit").addEventListener("click", closeEditForm);
//record a study session
document.getElementById("study-form").addEventListener("submit", function(event) {
    //prevent the page from refreshing
    event.preventDefault();

    //get the study session information
    const session = {
        module: document.getElementById("study-module").value.trim(),
        study_date: document.getElementById("study-date").value,
        duration: Number(document.getElementById("study-duration").value)
    };

    //send the study session to the backend
    fetch(API_URL + "/study-sessions", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(session)
    })
    .then(checkResponse)
    .then(function() {

        //display a success message
        document.getElementById("study-message").textContent =
            ("Study session saved successfully!");

        //clear the form
        document.getElementById("study-form").reset();

        //refresh the dashboard and chart
        loadDashboard();
        loadStudyChart();
    })
    .catch(showError);
});


//retrieve the study sessions
function loadStudyChart() {

    fetch(API_URL + "/study-sessions")
        .then(checkResponse)
        .then(displayStudyChart)
        .catch(showError);
}

//display the study time chart
function displayStudyChart(sessions) {
    //create arrays for the module names and study minutes
    const modules = [];
    const minutes = [];

    //loop through each study session
    for (const session of sessions) {
        //check if the module is already in the array
        const index = modules.indexOf(session.module);
        if (index === -1) {
            //add a new module and its study duration
            modules.push(session.module);
            minutes.push(session.duration);
        } else {
            //add the duration to the existing module
            minutes[index] = minutes[index] + session.duration;
        }
    }

    //create an array for study hours
    const hours = [];
    //convert minutes into hours
    for (const duration of minutes) {
        hours.push(Number((duration / 60).toFixed(2)));
    }
    //remove the previous chart
    if (studyChart !== null) {
        studyChart.destroy();
        studyChart = null;
    }

    //get the chart message element
    const message = document.getElementById("chart-message");
    //check if there are any study sessions
    if (sessions.length === 0) {
        message.textContent = ("No study sessions recorded yet.");
        return;
    }
    //clear the previous message
    message.textContent = "";
    //create the bar chart using chart.js
    studyChart = new Chart(document.getElementById("study-chart"), {
        //set the chart type
        type: "bar",
        data: {
            //display the module names
            labels: modules,
            datasets: [{
                //display the study hours
                label: "Study Hours",
                data: hours,

                //set the chart colours
                backgroundColor: [
                    "#6610F2",
                    "#F17105",
                    "#E6C229",
                    "#D11149"
                ],

                //round the corners of the bars
                borderRadius: 6
            }]
        },

        options: {

            //adjust the chart to different screen sizes
            responsive: true,
            maintainAspectRatio: false,

            scales: {
                y: {

                    //start the chart at zero
                    beginAtZero: true,

                    //display the hours label
                    title: {
                        display: true,
                        text: "Hours"
                    }
                }
            }
        }
    });
}

//load the dashboard when the website opens
loadDashboard();

//load the study chart when the website opens
loadStudyChart();