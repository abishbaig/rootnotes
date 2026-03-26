const withTimeout = (promise, ms, message = "Request timed out") => {
	let timerId;

	const timeoutPromise = new Promise((_, reject) => {
		timerId = setTimeout(() => {
			const error = new Error(message);
			error.name = "TimeoutError";
			reject(error);
		}, ms);
	});

	return Promise.race([promise, timeoutPromise]).finally(() => {
		clearTimeout(timerId);
	});
};

export default withTimeout;